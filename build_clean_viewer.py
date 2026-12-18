import html
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
FDS = ROOT / "fds"
DOCS = ROOT / "docs"
DOCS.mkdir(exist_ok=True)

STYLE = """
:root {
  color-scheme: light;
  --bg: #f6f8fa;
  --panel: #ffffff;
  --border: #d8dee4;
  --text: #24292f;
  --muted: #57606a;
  --accent: #0969da;
  --code-bg: #f6f8fa;
}
* { box-sizing: border-box; }
body {
  margin: 0;
  background: var(--bg);
  color: var(--text);
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
}
.topbar {
  position: sticky;
  top: 0;
  z-index: 10;
  height: 58px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  background: rgba(255, 255, 255, 0.96);
  border-bottom: 1px solid var(--border);
  backdrop-filter: blur(8px);
}
.topbar a { color: var(--text); text-decoration: none; font-weight: 600; }
.viewer-link { color: var(--accent) !important; font-size: 14px; }
.page {
  width: min(980px, calc(100% - 32px));
  margin: 24px auto 64px;
  background: var(--panel);
  border: 1px solid var(--border);
  border-radius: 8px;
  box-shadow: 0 1px 2px rgba(27,31,36,0.04);
  padding: 28px 32px 36px;
}
h1 { font-size: 28px; margin: 0 0 24px; }
h3 { font-size: 16px; margin: 22px 0 8px; }
.cell {
  position: relative;
  margin: 0 0 14px;
  background: var(--code-bg);
  border: 1px solid var(--border);
  border-radius: 6px;
  overflow: hidden;
}
.cell-header {
  height: 34px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 8px 0 12px;
  border-bottom: 1px solid var(--border);
  color: var(--muted);
  font-size: 12px;
}
.copy-button {
  border: 1px solid var(--border);
  border-radius: 6px;
  background: #fff;
  color: var(--text);
  padding: 3px 9px;
  cursor: pointer;
  font-size: 12px;
}
.copy-button:hover { background: #f3f4f6; }
.copy-button.copied { color: #1a7f37; border-color: #4ac26b; }
pre {
  margin: 0;
  padding: 16px;
  overflow-x: auto;
  line-height: 1.55;
  tab-size: 4;
  font-family: ui-monospace, SFMono-Regular, Consolas, "Liberation Mono", monospace;
  font-size: 13px;
  white-space: pre;
}
.index-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
}
.assignment-card {
  display: block;
  padding: 14px 16px;
  border: 1px solid var(--border);
  border-radius: 6px;
  background: #fff;
  color: var(--text);
  text-decoration: none;
}
.assignment-card:hover { border-color: #0969da; background: #f0f6ff; }
@media (max-width: 700px) {
  .page { width: calc(100% - 16px); margin-top: 8px; padding: 20px 14px; }
  .index-grid { grid-template-columns: 1fr; }
  .topbar { padding: 0 12px; }
}
"""

SCRIPT = """
<script>
document.querySelectorAll('.copy-button').forEach(function(button) {
  button.addEventListener('click', function() {
    var code = button.closest('.cell').querySelector('code').innerText;
    navigator.clipboard.writeText(code).then(function() {
      button.textContent = 'Copied';
      button.classList.add('copied');
      setTimeout(function() {
        button.textContent = 'Copy';
        button.classList.remove('copied');
      }, 1200);
    });
  });
});
</script>
"""


def page(title, body, back=True):
    topbar = '<a href="index.html">FDS Lab</a>'
    if back:
        topbar += '<a class="viewer-link" href="index.html">All assignments</a>'
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)}</title>
  <style>{STYLE}</style>
</head>
<body>
  <header class="topbar">{topbar}</header>
  <main class="page">
    {body}
  </main>
  {SCRIPT}
</body>
</html>
"""


notebooks = sorted(FDS.glob("Assignment*.ipynb"))
cards = []

for path in notebooks:
    notebook = json.loads(path.read_text(encoding="utf-8"))
    title = next(
        (cell["source"][0].lstrip("# ").strip()
         for cell in notebook["cells"]
         if cell["cell_type"] == "markdown" and cell.get("source")),
        path.stem,
    )

    body = [f"<h1>{html.escape(title)}</h1>"]
    code_number = 0
    for cell in notebook["cells"]:
        if cell["cell_type"] == "code":
            code_number += 1
            source = "".join(cell.get("source", [])).rstrip()
            body.append(
                f"""<h3>Cell {code_number}</h3>
<div class="cell">
  <div class="cell-header"><span>Python</span><button class="copy-button" type="button">Copy</button></div>
  <pre><code>{html.escape(source)}</code></pre>
</div>"""
            )

    html_name = path.stem + ".html"
    (DOCS / html_name).write_text(page(title, "\n".join(body)), encoding="utf-8")
    cards.append(f'<a class="assignment-card" href="{html_name}">{html.escape(title)}</a>')

index_body = "<h1>Fundamentals of Data Science</h1><div class=\"index-grid\">" + "".join(cards) + "</div>"
(DOCS / "index.html").write_text(page("FDS Lab Assignments", index_body, back=False), encoding="utf-8")

print(f"Built {len(notebooks)} clean assignment pages")
