"""0-Token local Markdown todo aggregator with file logging and --self-test.

Usage:
    python todo_scan.py --self-test
    python todo_scan.py --scan-dir ./notes --out ./shared/todo_summary.md
"""

from __future__ import annotations

import argparse
import logging
import re
import sys
import tempfile
from pathlib import Path

TODO_PATTERN = re.compile(r"^\s*-\s*\[\s\]\s+(.+?)\s*$")


def configure_logging(log_path: Path) -> None:
    logging.basicConfig(
        filename=log_path,
        level=logging.INFO,
        encoding="utf-8",
        format="%(asctime)s %(levelname)s %(message)s",
    )


def scan_todos(scan_dir: Path) -> list[tuple[str, str]]:
    """Collect deduplicated open todos as (relative_source, text)."""
    seen: set[str] = set()
    items: list[tuple[str, str]] = []

    if not scan_dir.exists():
        return items

    for md_file in sorted(scan_dir.rglob("*.md")):
        rel = md_file.relative_to(scan_dir).as_posix()
        for line in md_file.read_text(encoding="utf-8").splitlines():
            match = TODO_PATTERN.match(line)
            if not match:
                continue
            text = match.group(1).strip()
            if text not in seen:
                seen.add(text)
                items.append((rel, text))
    return items


def render_summary(items: list[tuple[str, str]]) -> str:
    lines = ["# 汇总待办（0-Token 自动生成）", ""]
    if not items:
        lines.append("- 当前没有未完成待办。")
    else:
        for src, text in items:
            lines.append(f"- [ ] {text}  `({src})`")
    lines.append("")
    return "\n".join(lines)


def run_self_test() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        notes = root / "notes"
        notes.mkdir()
        (notes / "a.md").write_text(
            "- [ ] 整理 README 示例\n- [x] 已完成条目\n- [ ] 给脚本加日志\n",
            encoding="utf-8",
        )
        (notes / "b.md").write_text(
            "- [ ] 给脚本加日志\n- [ ] 跑通 FTS5 自测\n",
            encoding="utf-8",
        )

        items = scan_todos(notes)
        assert len(items) == 3, f"expected 3 deduplicated items, got {len(items)}: {items}"

        out_file = root / "todo_summary.md"
        out_file.write_text(render_summary(items), encoding="utf-8")
        content = out_file.read_text(encoding="utf-8")
        assert out_file.exists(), "summary file was not created"
        assert "整理 README 示例" in content
        assert "已完成条目" not in content
        assert content.count("给脚本加日志") == 1
        assert "跑通 FTS5 自测" in content

    print("SELF_TEST_OK: todo_scan.py passed (3 deduplicated todos verified).")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Aggregate Markdown todos with 0 LLM tokens.")
    parser.add_argument("--scan-dir", type=Path, help="Directory containing .md files to scan.")
    parser.add_argument("--out", type=Path, help="Output summary Markdown path.")
    parser.add_argument("--self-test", action="store_true", help="Run offline self-test.")
    args = parser.parse_args()

    if args.self_test:
        return run_self_test()

    if not args.scan_dir or not args.out:
        parser.error("Provide --scan-dir and --out, or use --self-test.")

    configure_logging(Path(__file__).with_suffix(".log"))
    try:
        items = scan_todos(args.scan_dir)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(render_summary(items), encoding="utf-8")
        logging.info("Scanned %s -> %d unique todos written to %s", args.scan_dir, len(items), args.out)
        return 0
    except Exception:
        logging.exception("todo_scan failed")
        raise


if __name__ == "__main__":
    sys.exit(main())
