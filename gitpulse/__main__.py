"""GitPulse — Generate a beautiful HTML stats report from any git repo."""
import argparse
import sys
from pathlib import Path
from gitpulse.scanner import scan_repo
from gitpulse.report import generate_report


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="gitpulse",
        description="📊 GitPulse — Git repository stats visualizer",
    )
    parser.add_argument("repo", nargs="?", default=".", help="Path to git repo (default: current dir)")
    parser.add_argument("--output", "-o", default="gitpulse-report.html", help="Output HTML file")
    parser.add_argument("--json", action="store_true", help="Output raw JSON instead of HTML")
    args = parser.parse_args()

    repo_path = Path(args.repo).resolve()
    if not (repo_path / ".git").exists():
        print(f"❌ Not a git repository: {repo_path}")
        sys.exit(1)

    print(f"📊 Scanning {repo_path}...")
    stats = scan_repo(repo_path)

    if args.json:
        import json
        print(json.dumps(stats, indent=2, default=str))
    else:
        html = generate_report(stats, repo_path.name)
        Path(args.output).write_text(html, encoding="utf-8")
        print(f"✅ Report saved: {args.output}")


if __name__ == "__main__":
    main()
