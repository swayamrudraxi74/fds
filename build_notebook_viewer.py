import re
from pathlib import Path

import nbformat as nbf
from nbconvert import HTMLExporter


ROOT = Path(__file__).resolve().parent
FDS = ROOT / "fds"
DOCS = ROOT / "docs"
DOCS.mkdir(exist_ok=True)

SOURCE = Path(
    r"C:\Users\SWAYAM\AppData\Roaming\Code\agentSessionData"
    r"\69e96255-29bc-4d6b-83bd-7d1aef0fd686"
    r"\attachments\8b42b42d-9af8-473b-a95f-00a4ccaa1cb4\Pasted text #1.txt"
)

NAMES = [
    "Assignment 1 - Data Collection & Understanding.ipynb",
    "Assignment 2 - Missing Values.ipynb",
    "Assignment 3 - Outlier Detection.ipynb",
    "Assignment 4 - Transformation & Feature Engineering.ipynb",
    "Assignment 5 - EDA (Heart Disease).ipynb",
    "Assignment 6 - Simple Linear Regression.ipynb",
    "Assignment 7 - House Price Prediction (Bengaluru).ipynb",
    "Assignment 8 - Multiple Linear Regression.ipynb",
    "Assignment 9 - KNN (Breast Cancer).ipynb",
    "Assignment 10 - K-Means (Mall Customers).ipynb",
]

COUNTS = [16, 13, 12, 7, 20, 11, 11, 10, 9, 10]

text = SOURCE.read_text(encoding="utf-8")
headings = list(re.finditer(r"^## (Assignment \d+:.+)$", text, re.MULTILINE))

COPY_CSS = """
<style>
body { background: #fff; }
.jp-InputArea, .input_area {
  position: relative;
}
.copy-code-button {
  position: absolute;
  top: 8px;
  right: 8px;
  z-index: 20;
  border: 1px solid #d0d7de;
  border-radius: 6px;
  background: #f6f8fa;
  color: #24292f;
  font-family: -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;
  font-size: 12px;
  line-height: 20px;
  padding: 2px 8px;
  cursor: pointer;
}
.copy-code-button:hover { background: #eef1f4; }
.copy-code-button.copied { background: #dafbe1; border-color: #2da44e; }
</style>
"""

COPY_SCRIPT = """
<script>
document.addEventListener("DOMContentLoaded", function () {
  var areas = document.querySelectorAll(
    ".jp-CodeCell .jp-InputArea, .code_cell .input_area"
  );
  areas.forEach(function (area) {
    if (area.querySelector(".copy-code-button")) return;
    var code = area.querySelector("pre, code");
    if (!code) return;
    var button = document.createElement("button");
    button.type = "button";
    button.className = "copy-code-button";
    button.textContent = "Copy";
    button.addEventListener("click", function () {
      var text = code.innerText;
      var done = function () {
        button.textContent = "Copied";
        button.classList.add("copied");
        setTimeout(function () {
          button.textContent = "Copy";
          button.classList.remove("copied");
        }, 1500);
      };
      if (navigator.clipboard && window.isSecureContext) {
        navigator.clipboard.writeText(text).then(done);
      } else {
        var ta = document.createElement("textarea");
        ta.value = text;
        ta.style.position = "fixed";
        ta.style.opacity = "0";
        document.body.appendChild(ta);
        ta.select();
        document.execCommand("copy");
        document.body.removeChild(ta);
        done();
      }
    });
    area.appendChild(button);
  });
});
</script>
"""

for index, heading in enumerate(headings):
    section_end = headings[index + 1].start() if index + 1 < len(headings) else len(text)
    section = text[heading.end():section_end]

    marker_positions = list(re.finditer(r"\*\*Cell\s+\d+", section))
    codes = []
    for marker_index, marker in enumerate(marker_positions):
        next_marker = marker_positions[marker_index + 1].start() if marker_index + 1 < len(marker_positions) else len(section)
        cell_text = section[marker.end():next_marker]
        opening = re.search(r"```(?:python)?\n", cell_text)
        if opening:
            closing = cell_text.find("```", opening.end())
            if closing != -1:
                codes.append(cell_text[opening.end():closing].strip())

    if len(codes) != COUNTS[index]:
        raise RuntimeError(f"{heading.group(1)}: found {len(codes)} code cells")

    notebook = nbf.v4.new_notebook()
    notebook.metadata = {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3"},
    }
    notebook.cells.append(nbf.v4.new_markdown_cell(f"# {heading.group(1).strip()}"))
    for cell_number, code in enumerate(codes, start=1):
        notebook.cells.append(nbf.v4.new_markdown_cell(f"### Cell {cell_number}"))
        notebook.cells.append(nbf.v4.new_code_cell(code))

    nbf.write(notebook, FDS / NAMES[index])
    nbf.validate(notebook)

    exporter = HTMLExporter(template_name="lab")
    html, _ = exporter.from_notebook_node(notebook)
    html = html.replace("</head>", COPY_CSS + "</head>")
    html = html.replace("</body>", COPY_SCRIPT + "</body>")
    (DOCS / NAMES[index].replace(".ipynb", ".html")).write_text(html, encoding="utf-8")

links = "\n".join(
    f'- <a href="{name.replace(".ipynb", ".html")}">{name.replace(".ipynb", "")}</a>'
    for name in NAMES
)

index_html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>FDS Lab Assignments</title>
  <style>
    body {{ max-width: 900px; margin: 40px auto; padding: 0 20px; font-family: Arial, sans-serif; }}
    h1 {{ margin-bottom: 28px; }}
    li {{ margin: 12px 0; }}
    a {{ color: #0969da; text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
  </style>
</head>
<body>
  <h1>Fundamentals of Data Science - Lab Assignments</h1>
  <ol>
    {links.replace(chr(10), chr(10) + "    ")}
  </ol>
</body>
</html>
"""
(DOCS / "index.html").write_text(index_html, encoding="utf-8")
print("Built clean notebooks and copy-button HTML viewer")
