-- M1.7 合成 Trilium 快照结构（仅用于离线单测，不含任何真实数据）。
-- 关联键假设：notes.blobId -> blobs.blobId，正文位于 blobs.content。

CREATE TABLE notes (
    noteId TEXT PRIMARY KEY,
    title TEXT NOT NULL DEFAULT '',
    type TEXT NOT NULL DEFAULT 'text',
    isDeleted INTEGER NOT NULL DEFAULT 0,
    isProtected INTEGER NOT NULL DEFAULT 0,
    blobId TEXT,
    dateCreated TEXT,
    dateModified TEXT
);

CREATE TABLE branches (
    branchId TEXT PRIMARY KEY,
    noteId TEXT NOT NULL,
    parentNoteId TEXT NOT NULL,
    notePosition INTEGER NOT NULL DEFAULT 0,
    isDeleted INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE blobs (
    blobId TEXT PRIMARY KEY,
    content
);

CREATE TABLE attributes (
    attributeId TEXT PRIMARY KEY,
    noteId TEXT NOT NULL,
    type TEXT NOT NULL,
    name TEXT NOT NULL,
    value TEXT NOT NULL DEFAULT '',
    isDeleted INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE revisions (
    revisionId TEXT PRIMARY KEY,
    noteId TEXT NOT NULL,
    isDeleted INTEGER NOT NULL DEFAULT 0
);
