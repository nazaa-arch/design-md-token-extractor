"""CLI entrypoint for design-md-token-extractor."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .generator import check_design_md_drift, generate_design_md, to_json_report
from .scanner import scan_project


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="design-md-extractor",
        description="Extract Tailwind CSS tokens and Next.js component signatures into DESIGN.md.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    extract_cmd = sub.add_parser("extract", help="Scan a project directory and emit DESIGN.md or JSON.")
    extract_cmd.add_argument("project_dir", help="Path to Next.js / Tailwind project directory.")
    extract_cmd.add_argument("--output", "-o", help="Write output to file instead of stdout.")
    extract_cmd.add_argument("--format", choices=["md", "json"], default="md", help="Output format.")

    diff_cmd = sub.add_parser("diff", help="Check drift between project code and existing DESIGN.md.")
    diff_cmd.add_argument("project_dir", help="Path to Next.js / Tailwind project directory.")
    diff_cmd.add_argument("--design-md", required=True, help="Path to existing DESIGN.md file.")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    project_path = Path(args.project_dir)
    if not project_path.is_dir():
        print(f"Error: directory not found: {project_path}", file=sys.stderr)
        return 2

    tokens = scan_project(project_path)

    if args.command == "extract":
        output_text = generate_design_md(tokens) if args.format == "md" else to_json_report(tokens)
        if args.output:
            out_path = Path(args.output)
            out_path.write_text(output_text, encoding="utf-8")
            print(f"Wrote {out_path} ({len(tokens.colors)} colors, {len(tokens.components)} components)")
        else:
            print(output_text)
        return 0

    if args.command == "diff":
        design_path = Path(args.design_md)
        if not design_path.is_file():
            print(f"Error: DESIGN.md not found: {design_path}", file=sys.stderr)
            return 2
        drift = check_design_md_drift(tokens, design_path.read_text(encoding="utf-8"))
        print(json.dumps(drift, indent=2))
        has_drift = any(drift.values())
        return 1 if has_drift else 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
