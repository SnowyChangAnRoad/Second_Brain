-- =============================================================================
-- Second Brain - Derived SQLite Index Schema (Canonical Contract v1)
-- =============================================================================
-- Truth source: Markdown Vault (vault/{public,private}/{raw,wiki}/).
-- This SQLite database (data/brain.db) is 100% rebuildable from vault/.
--
-- Connection PRAGMAs (MUST be executed by index/db.py on every connection):
--   PRAGMA journal_mode = WAL;
--   PRAGMA synchronous = NORMAL;
--   PRAGMA foreign_keys = ON;
--   PRAGMA busy_timeout = 5000;
--
-- Extension requirement:
--   sqlite-vec MUST be loaded (sqlite_vec.load(conn)) before executing the
--   `vec_chunks` virtual table DDL below.
--   index/db.py replaces `float[512]` with `float[<embedding.dimension>]`
--   when initializing with a different embedding model (e.g., 1024 for bge-m3).
-- =============================================================================

-- -----------------------------------------------------------------------------
-- 1. Metadata & Fingerprints
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS meta (
    key         TEXT PRIMARY KEY,
    value       TEXT NOT NULL,
    updated_at  TEXT NOT NULL
);

-- -----------------------------------------------------------------------------
-- 2. Pages (1 row per Markdown document under vault/{scope}/{raw,wiki}/)
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS pages (
    doc_id            TEXT PRIMARY KEY,
    layer             TEXT NOT NULL CHECK (layer IN ('raw', 'wiki')),
    visibility        TEXT NOT NULL CHECK (visibility IN ('public', 'private')),
    source_type       TEXT NOT NULL CHECK (source_type IN ('firefly', 'plan', 'trilium', 'wiki', 'manual')),
    source_path       TEXT NOT NULL,
    vault_path        TEXT NOT NULL UNIQUE,
    source_hash       TEXT NOT NULL,
    file_hash         TEXT NOT NULL,
    title             TEXT NOT NULL,
    summary           TEXT NOT NULL DEFAULT '',
    status            TEXT NOT NULL DEFAULT 'active'
                      CHECK (status IN ('active', 'archived', 'superseded', 'draft', 'needs_review')),
    supersedes_id     TEXT REFERENCES pages(doc_id) ON DELETE SET NULL,
    tags_json         TEXT NOT NULL DEFAULT '[]',
    frontmatter_json  TEXT NOT NULL DEFAULT '{}',
    word_count        INTEGER NOT NULL DEFAULT 0,
    created_at        TEXT,
    updated_at        TEXT NOT NULL,
    indexed_at        TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_pages_visibility_layer ON pages(visibility, layer);
CREATE INDEX IF NOT EXISTS idx_pages_source_type ON pages(source_type);
CREATE INDEX IF NOT EXISTS idx_pages_status ON pages(status);
CREATE INDEX IF NOT EXISTS idx_pages_file_hash ON pages(file_hash);

-- -----------------------------------------------------------------------------
-- 3. Chunks (Markdown heading-aware segments for vector & hybrid retrieval)
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS chunks (
    chunk_id        TEXT PRIMARY KEY,
    doc_id          TEXT NOT NULL REFERENCES pages(doc_id) ON DELETE CASCADE,
    visibility      TEXT NOT NULL CHECK (visibility IN ('public', 'private')),
    layer           TEXT NOT NULL CHECK (layer IN ('raw', 'wiki')),
    chunk_index     INTEGER NOT NULL,
    heading_path    TEXT NOT NULL DEFAULT '',
    content         TEXT NOT NULL,
    content_hash    TEXT NOT NULL,
    char_start      INTEGER NOT NULL,
    char_end        INTEGER NOT NULL,
    token_estimate  INTEGER NOT NULL DEFAULT 0,
    embedded_at     TEXT,
    UNIQUE (doc_id, chunk_index)
);

CREATE INDEX IF NOT EXISTS idx_chunks_doc_id ON chunks(doc_id);
CREATE INDEX IF NOT EXISTS idx_chunks_visibility_layer ON chunks(visibility, layer);
CREATE INDEX IF NOT EXISTS idx_chunks_content_hash ON chunks(content_hash);

-- -----------------------------------------------------------------------------
-- 4. Full-Text Search (FTS5 with pre-tokenized Chinese text)
-- -----------------------------------------------------------------------------
-- Standalone FTS5 tables (NOT external-content) so incremental updates can
-- cleanly DELETE by doc_id and re-INSERT without trigger desync.
-- Text columns store space-separated tokens produced by jieba / bigram.
CREATE VIRTUAL TABLE IF NOT EXISTS pages_fts USING fts5(
    doc_id       UNINDEXED,
    visibility   UNINDEXED,
    layer        UNINDEXED,
    title_seg,
    summary_seg,
    tags_seg,
    body_seg,
    tokenize = 'unicode61 remove_diacritics 2'
);

CREATE VIRTUAL TABLE IF NOT EXISTS chunks_fts USING fts5(
    chunk_id          UNINDEXED,
    doc_id            UNINDEXED,
    visibility        UNINDEXED,
    layer             UNINDEXED,
    heading_path_seg,
    content_seg,
    tokenize = 'unicode61 remove_diacritics 2'
);

-- -----------------------------------------------------------------------------
-- 5. Vector Index Mapping & sqlite-vec Virtual Table
-- -----------------------------------------------------------------------------
-- Using an explicit integer rowid mapping table keeps vec0 DDL compatible
-- across sqlite-vec 0.1.x versions and enforces scope filtering via JOIN.
CREATE TABLE IF NOT EXISTS chunk_vec_map (
    vec_rowid   INTEGER PRIMARY KEY AUTOINCREMENT,
    chunk_id    TEXT NOT NULL UNIQUE REFERENCES chunks(chunk_id) ON DELETE CASCADE,
    doc_id      TEXT NOT NULL REFERENCES pages(doc_id) ON DELETE CASCADE,
    visibility  TEXT NOT NULL CHECK (visibility IN ('public', 'private')),
    model_name  TEXT NOT NULL,
    updated_at  TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_chunk_vec_map_doc ON chunk_vec_map(doc_id);
CREATE INDEX IF NOT EXISTS idx_chunk_vec_map_visibility ON chunk_vec_map(visibility);

CREATE VIRTUAL TABLE IF NOT EXISTS vec_chunks USING vec0(
    embedding float[512]
);

-- -----------------------------------------------------------------------------
-- 6. Knowledge Graph: Entities & Links
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS entities (
    entity_id        TEXT PRIMARY KEY,
    name             TEXT NOT NULL,
    normalized_name  TEXT NOT NULL,
    entity_type      TEXT NOT NULL DEFAULT 'concept'
                     CHECK (entity_type IN ('concept', 'tool', 'project', 'person', 'topic', 'decision', 'other')),
    visibility       TEXT NOT NULL CHECK (visibility IN ('public', 'private')),
    description      TEXT NOT NULL DEFAULT '',
    page_doc_id      TEXT REFERENCES pages(doc_id) ON DELETE SET NULL,
    created_at       TEXT NOT NULL,
    updated_at       TEXT NOT NULL,
    UNIQUE (normalized_name, entity_type, visibility)
);

CREATE INDEX IF NOT EXISTS idx_entities_visibility ON entities(visibility);

CREATE TABLE IF NOT EXISTS page_entities (
    doc_id         TEXT NOT NULL REFERENCES pages(doc_id) ON DELETE CASCADE,
    entity_id      TEXT NOT NULL REFERENCES entities(entity_id) ON DELETE CASCADE,
    mention_count  INTEGER NOT NULL DEFAULT 1,
    PRIMARY KEY (doc_id, entity_id)
);

CREATE TABLE IF NOT EXISTS links (
    link_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    src_doc_id   TEXT NOT NULL REFERENCES pages(doc_id) ON DELETE CASCADE,
    dst_doc_id   TEXT REFERENCES pages(doc_id) ON DELETE SET NULL,
    raw_target   TEXT NOT NULL,
    link_type    TEXT NOT NULL CHECK (link_type IN ('wikilink', 'markdown', 'source_ref', 'supersedes', 'related')),
    visibility   TEXT NOT NULL CHECK (visibility IN ('public', 'private')),
    context      TEXT NOT NULL DEFAULT '',
    is_resolved  INTEGER NOT NULL DEFAULT 0 CHECK (is_resolved IN (0, 1))
);

CREATE INDEX IF NOT EXISTS idx_links_src ON links(src_doc_id);
CREATE INDEX IF NOT EXISTS idx_links_dst ON links(dst_doc_id);
CREATE INDEX IF NOT EXISTS idx_links_visibility_resolved ON links(visibility, is_resolved);

-- -----------------------------------------------------------------------------
-- 7. Temporal Memory: Atomic Facts & Conflict Review Queue
-- -----------------------------------------------------------------------------
-- Core invariant: conflicting facts are NEVER silently overwritten.
-- Insert new facts with status='needs_review' and enqueue a review_queue row.
CREATE TABLE IF NOT EXISTS facts (
    fact_id          TEXT PRIMARY KEY,
    topic            TEXT NOT NULL,
    subject          TEXT NOT NULL,
    predicate        TEXT NOT NULL,
    object           TEXT NOT NULL,
    statement        TEXT NOT NULL,
    visibility       TEXT NOT NULL CHECK (visibility IN ('public', 'private')),
    source_doc_id    TEXT NOT NULL REFERENCES pages(doc_id) ON DELETE CASCADE,
    evidence_quote   TEXT NOT NULL,
    evidence_anchor  TEXT NOT NULL DEFAULT '',
    valid_from       TEXT,
    valid_to         TEXT,
    status           TEXT NOT NULL DEFAULT 'current'
                     CHECK (status IN ('current', 'superseded', 'needs_review', 'disputed', 'retracted')),
    supersedes_id    TEXT REFERENCES facts(fact_id) ON DELETE SET NULL,
    confidence       REAL NOT NULL DEFAULT 1.0 CHECK (confidence >= 0.0 AND confidence <= 1.0),
    extracted_by     TEXT NOT NULL DEFAULT '',
    created_at       TEXT NOT NULL,
    updated_at       TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_facts_topic_vis_status ON facts(topic, visibility, status);
CREATE INDEX IF NOT EXISTS idx_facts_source_doc ON facts(source_doc_id);
CREATE INDEX IF NOT EXISTS idx_facts_supersedes ON facts(supersedes_id);

CREATE TABLE IF NOT EXISTS review_queue (
    review_id         TEXT PRIMARY KEY,
    visibility        TEXT NOT NULL CHECK (visibility IN ('public', 'private')),
    topic             TEXT NOT NULL,
    conflict_type     TEXT NOT NULL
                      CHECK (conflict_type IN ('supersedes_candidate', 'contradiction', 'duplicate_merge', 'low_confidence', 'temporal_cycle')),
    existing_fact_id  TEXT REFERENCES facts(fact_id) ON DELETE CASCADE,
    proposed_fact_id  TEXT REFERENCES facts(fact_id) ON DELETE CASCADE,
    reason            TEXT NOT NULL,
    evidence_summary  TEXT NOT NULL DEFAULT '',
    status            TEXT NOT NULL DEFAULT 'pending'
                      CHECK (status IN ('pending', 'accepted_supersede', 'rejected_keep_old', 'coexist', 'dismissed')),
    resolution_note   TEXT NOT NULL DEFAULT '',
    created_at        TEXT NOT NULL,
    resolved_at       TEXT
);

CREATE INDEX IF NOT EXISTS idx_review_status_vis ON review_queue(status, visibility);
CREATE INDEX IF NOT EXISTS idx_review_topic ON review_queue(topic);

-- -----------------------------------------------------------------------------
-- 8. Audit & Telemetry Log (mirrors vault log.md)
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS ingest_log (
    run_id             TEXT PRIMARY KEY,
    doc_id             TEXT REFERENCES pages(doc_id) ON DELETE SET NULL,
    visibility         TEXT NOT NULL CHECK (visibility IN ('public', 'private')),
    action             TEXT NOT NULL
                       CHECK (action IN ('ingest', 'update', 'skip', 'lint', 'review', 'rebuild', 'error')),
    source_hash        TEXT,
    model              TEXT NOT NULL DEFAULT '',
    prompt_tokens      INTEGER NOT NULL DEFAULT 0,
    completion_tokens  INTEGER NOT NULL DEFAULT 0,
    latency_ms         INTEGER NOT NULL DEFAULT 0,
    status             TEXT NOT NULL CHECK (status IN ('ok', 'failed', 'skipped')),
    detail             TEXT NOT NULL DEFAULT '',
    created_at         TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_ingest_log_doc ON ingest_log(doc_id);
CREATE INDEX IF NOT EXISTS idx_ingest_log_created ON ingest_log(created_at);
