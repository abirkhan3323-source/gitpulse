"""Git repository scanner — collects commit stats, file counts, author data."""

import subprocess
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


def _run(cmd: list[str], cwd: Path) -> str:
    try:
        result = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, check=True)
        return result.stdout.strip()
    except subprocess.CalledProcessError:
        return ""


def scan_repo(repo_path: Path) -> dict:
    stats: dict = {}

    # Total commits
    total = _run(["git", "rev-list", "--count", "HEAD"], repo_path)
    stats["total_commits"] = int(total) if total.isdigit() else 0

    # First commit date
    first = _run(["git", "log", "--reverse", "--format=%aI", "--max-count=1"], repo_path)
    stats["first_commit"] = first

    # Last commit date
    last = _run(["git", "log", "--format=%aI", "--max-count=1"], repo_path)
    stats["last_commit"] = last

    # Authors
    author_lines = _run(["git", "shortlog", "-sne", "HEAD"], repo_path)
    authors = []
    for line in author_lines.split("\n"):
        if not line.strip():
            continue
        parts = line.strip().split("\t")
        if len(parts) >= 2:
            authors.append({"commits": int(parts[0].strip()), "name": parts[1]})
    stats["authors"] = sorted(authors, key=lambda a: a["commits"], reverse=True)

    # Commit count per author
    author_commit_lines = _run(["git", "shortlog", "-sn", "HEAD"], repo_path)
    stats["commits_per_author"] = {}
    for line in author_commit_lines.split("\n"):
        if not line.strip():
            continue
        parts = line.strip().split("\t")
        if len(parts) >= 2:
            stats["commits_per_author"][parts[1]] = int(parts[0].strip())

    # File count by extension
    file_lines = _run(["git", "ls-files"], repo_path)
    exts = Counter()
    total_files = 0
    for line in file_lines.split("\n"):
        if not line:
            continue
        total_files += 1
        suffix = Path(line).suffix.lower()
        exts[suffix or "(no ext)"] += 1
    stats["total_files"] = total_files
    stats["file_extensions"] = dict(exts.most_common(15))

    # Lines of code (rough)
    loc_output = _run(["git", "ls-files"], repo_path)
    loc_by_ext = Counter()
    total_loc = 0
    for filepath in loc_output.split("\n"):
        if not filepath:
            continue
        ext = Path(filepath).suffix.lower() or "(no ext)"
        try:
            text = (repo_path / filepath).read_text(encoding="utf-8", errors="ignore")
            count = len(text.split("\n"))
            loc_by_ext[ext] += count
            total_loc += count
        except (OSError, UnicodeDecodeError):
            pass
    stats["total_loc"] = total_loc
    stats["loc_by_extension"] = dict(loc_by_ext.most_common(10))

    # Weekly commits (last 26 weeks)
    daily = _run(
        ["git", "log", "--format=%aI", "--since=26 weeks ago"], repo_path
    )
    weekly = Counter()
    for line in daily.split("\n"):
        if not line:
            continue
        try:
            dt = datetime.fromisoformat(line)
            week_key = dt.strftime("%Y-W%W")
            weekly[week_key] += 1
        except ValueError:
            pass
    stats["weekly_commits"] = dict(sorted(weekly.items()))

    # Branches
    branches_out = _run(["git", "branch"], repo_path)
    branches = [b.strip().lstrip("* ") for b in branches_out.split("\n") if b.strip()]
    stats["branches"] = branches
    stats["total_branches"] = len(branches)

    # Repo age in days
    if first:
        try:
            first_dt = datetime.fromisoformat(first)
            age = (datetime.now(timezone.utc) - first_dt).days
            stats["age_days"] = age
        except ValueError:
            stats["age_days"] = 0

    return stats
