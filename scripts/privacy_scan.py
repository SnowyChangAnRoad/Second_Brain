"""M0.4 隐私扫描 CLI：检查敏感信息与禁止入库路径。

用法：
  uv run python scripts/privacy_scan.py --all-tracked
  uv run python scripts/privacy_scan.py --paths vault/public docs

命中时仅输出 `文件:行号:规则名`（不回显敏感值），并返回非零退出码。
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from second_brain.privacy import PrivacyHit, scan_paths, scan_tracked_files  # noqa: E402


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Second Brain privacy scanner")
    parser.add_argument("--paths", nargs="+", default=None, help="要扫描的文件或目录")
    parser.add_argument(
        "--all-tracked",
        action="store_true",
        help="通过 git ls-files 扫描全部受追踪文件",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.all_tracked and not args.paths:
        parser.error("must specify --paths ... or --all-tracked")

    hits: list[PrivacyHit] = []
    if args.all_tracked:
        hits.extend(scan_tracked_files(REPO_ROOT))
    if args.paths:
        hits.extend(scan_paths([Path(p) for p in args.paths], repo_root=REPO_ROOT))

    unique = {(Path(h.path), h.line, h.rule): h for h in hits}
    unique_hits = sorted(unique.values(), key=lambda h: (h.path, h.line, h.rule))
    for hit in unique_hits:
        print(hit.format())
    print(f"hits={len(unique_hits)}")
    return 1 if unique_hits else 0


if __name__ == "__main__":
    raise SystemExit(main())
