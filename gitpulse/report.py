"""Generate a beautiful HTML stats report from git scanning data."""


def generate_report(stats: dict, repo_name: str) -> str:
    authors_html = ""
    for a in stats.get("authors", [])[:10]:
        pct = (a["commits"] / max(stats["total_commits"], 1)) * 100
        authors_html += f"""
        <div class="author-row">
          <span class="author-name">{_esc(a['name'])}</span>
          <span class="author-bar-wrap"><span class="author-bar" style="width:{pct:.0f}%"></span></span>
          <span class="author-count">{a['commits']} commits</span>
        </div>"""

    ext_colors = [
        "#38bdf8", "#818cf8", "#34d399", "#fbbf24", "#f472b6",
        "#a78bfa", "#fb923c", "#22d3ee", "#e879f9", "#4ade80",
        "#60a5fa", "#f87171", "#c084fc", "#2dd4bf", "#facc15",
    ]
    ext_items = ""
    for i, (ext, count) in enumerate(stats.get("file_extensions", {}).items()):
        ext_items += f"""<div class="ext-item">
          <span class="ext-dot" style="background:{ext_colors[i % len(ext_colors)]}"></span>
          <span class="ext-name">{_esc(ext)}</span>
          <span class="ext-count">{count}</span>
        </div>"""

    loc_items = ""
    for ext, count in stats.get("loc_by_extension", {}).items():
        loc_items += f"""<div class="loc-row">
          <span>{_esc(ext)}</span>
          <span class="loc-count">{count:,} lines</span>
        </div>"""

    weekly_labels = list(stats.get("weekly_commits", {}).keys())
    weekly_data = list(stats.get("weekly_commits", {}).values())

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>GitPulse — {_esc(repo_name)} Stats</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',system-ui,sans-serif; background:#0f172a; color:#e2e8f0; padding:32px 24px; }}
.container {{ max-width:960px; margin:0 auto; }}
h1 {{ font-size:1.6rem; margin-bottom:6px; letter-spacing:-0.5px; }}
h2 {{ font-size:1.05rem; margin-bottom:16px; color:#94a3b8; }}
.subtitle {{ color:#64748b; font-size:0.85rem; margin-bottom:28px; }}
.grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(200px,1fr)); gap:14px; margin-bottom:28px; }}
.card {{ background:#1e293b; border:1px solid #334155; border-radius:12px; padding:20px; }}
.card.big {{ grid-column:span 2; }}
.stat-label {{ font-size:0.72rem; color:#64748b; text-transform:uppercase; letter-spacing:0.5px; }}
.stat-value {{ font-size:1.6rem; font-weight:700; margin-top:4px; }}
.chart-card {{ background:#1e293b; border:1px solid #334155; border-radius:12px; padding:20px; margin-bottom:20px; }}
.chart-card h3 {{ font-size:0.85rem; color:#94a3b8; margin-bottom:12px; }}
.chart-card canvas {{ max-height:280px; }}
.author-row {{ display:flex; align-items:center; gap:10px; padding:7px 0; font-size:0.82rem; }}
.author-name {{ width:160px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }}
.author-bar-wrap {{ flex:1; height:8px; background:#334155; border-radius:4px; overflow:hidden; }}
.author-bar {{ height:100%; background:linear-gradient(90deg,#38bdf8,#818cf8); border-radius:4px; }}
.author-count {{ color:#64748b; font-size:0.75rem; min-width:75px; text-align:right; }}
.ext-item {{ display:flex; align-items:center; gap:8px; padding:5px 0; font-size:0.82rem; }}
.ext-dot {{ width:10px; height:10px; border-radius:50%; flex-shrink:0; }}
.ext-name {{ flex:1; }}
.ext-count {{ color:#64748b; }}
.loc-row {{ display:flex; justify-content:space-between; padding:4px 0; font-size:0.82rem; }}
.loc-count {{ color:#64748b; }}
.section {{ margin-bottom:28px; }}
.section h3 {{ font-size:1rem; margin-bottom:12px; color:#cbd5e1; }}
.two-col {{ display:grid; grid-template-columns:1fr 1fr; gap:20px; }}
@media(max-width:640px) {{ .card.big {{ grid-column:span 1; }} .two-col {{ grid-template-columns:1fr; }} }}
</style>
</head>
<body>
<div class="container">

<h1>📊 {_esc(repo_name)}</h1>
<p class="subtitle">Generated {stats.get('_generated_at', 'now')} — {stats['total_commits']} commits over {stats.get('age_days', 0)} days</p>

<div class="grid">
  <div class="card"><span class="stat-label">Total Commits</span><div class="stat-value">{stats['total_commits']:,}</div></div>
  <div class="card"><span class="stat-label">Total Files</span><div class="stat-value">{stats['total_files']:,}</div></div>
  <div class="card"><span class="stat-label">Lines of Code</span><div class="stat-value">{stats['total_loc']:,}</div></div>
  <div class="card"><span class="stat-label">Branches</span><div class="stat-value">{stats['total_branches']}</div></div>
  <div class="card"><span class="stat-label">Contributors</span><div class="stat-value">{len(stats.get('authors',[]))}</div></div>
  <div class="card"><span class="stat-label">Repo Age</span><div class="stat-value">{stats.get('age_days', 0):,} days</div></div>
</div>

<div class="chart-card">
  <h3>Weekly Commits (Last 26 Weeks)</h3>
  <canvas id="weeklyChart"></canvas>
</div>

<div class="two-col">
  <div class="chart-card">
    <h3>Commits per Author</h3>
    {authors_html or '<p style="color:#64748b;font-size:0.82rem">No data</p>'}
  </div>
  <div class="chart-card">
    <h3>Lines of Code by Type</h3>
    {loc_items or '<p style="color:#64748b;font-size:0.82rem">No data</p>'}
  </div>
</div>
<div class="chart-card">
  <h3>Files by Extension</h3>
  <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:2px">
    {ext_items}
  </div>
</div>

</div>

<script>
new Chart(document.getElementById('weeklyChart'), {{
  type: 'bar',
  data: {{
    labels: {weekly_labels},
    datasets: [{{ label:'Commits', data:{weekly_data}, backgroundColor:'#818cf8', borderRadius:4 }}]
  }},
  options: {{
    responsive:true, maintainAspectRatio:false,
    plugins: {{ legend:{{ display:false }} }},
    scales: {{
      x: {{ grid:{{ color:'rgba(51,65,85,0.3)' }}, ticks:{{ color:'#94a3b8', font:{{ size:9 }} }} }},
      y: {{ grid:{{ color:'rgba(51,65,85,0.3)' }}, ticks:{{ color:'#94a3b8', font:{{ size:10 }} }} }}
    }}
  }}
}});
</script>
</body>
</html>"""


def _esc(s: str) -> str:
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")
