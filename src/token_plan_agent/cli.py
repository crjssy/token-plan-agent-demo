from __future__ import annotations

import argparse
from pathlib import Path

from .agents import run_agent_pipeline


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run a small multi-agent codebase assessment workflow.")
    parser.add_argument("--goal", required=True, help="Assessment goal for the agent workflow.")
    parser.add_argument("--repo", default=".", help="Repository or project directory to scan.")
    parser.add_argument("--context", default="", help="Optional business context.")
    parser.add_argument("--output", default="", help="Optional Markdown output path.")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    result = run_agent_pipeline(goal=args.goal, repo=args.repo, business_context=args.context)

    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(result.report, encoding="utf-8")

    print(result.report)


if __name__ == "__main__":
    main()

