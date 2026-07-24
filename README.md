# 📊 GitPulse — Git Repository Stats Visualizer

Scan any git repository and generate a beautiful, interactive HTML stats report. Commit history, author breakdown, file type distribution, lines of code by language, weekly activity chart — all in one self-contained HTML file.

## ✨ Features

- 📈 **Interactive charts** — weekly commit activity bar chart (Chart.js)
- 👥 **Author breakdown** — commits per contributor with percentage bars
- 📁 **File type analysis** — color-coded extension distribution
- 📝 **Lines of code** — LOC by file type
- 📅 **Repo age & stats** — first commit, total commits, branches, files
- 🎨 **Beautiful dark theme** — professional, ready to share
- 📄 **Self-contained HTML** — no server needed, share the report file
- 🔧 **JSON output mode** — `--json` for piping to other tools

## 🚀 Install

```bash
pip install -e .
```

## 🛠️ Usage

```bash
# Generate HTML report
gitpulse .                           # Current repo
gitpulse ~/projects/my-app           # Any repo
gitpulse . -o stats.html             # Custom output path

# JSON output (for scripting)
gitpulse . --json
```

### Example Output

```
📊 Scanning /home/user/projects/my-app...
✅ Report saved: gitpulse-report.html
```

Open the HTML file in any browser to see:

- KPI cards: total commits, files, LOC, branches, contributors, repo age
- Bar chart of weekly commit activity
- Author contribution breakdown
- File extension distribution
- Lines of code by language

## 📁 Structure

```
gitpulse/
├── gitpulse/
│   ├── __init__.py
│   ├── __main__.py      # CLI entry point
│   ├── scanner.py       # Git data collector
│   └── report.py        # HTML report generator
├── pyproject.toml
└── README.md
```

## 📄 License

MIT
