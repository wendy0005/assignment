from pathlib import Path
import html as html_lib
import re
import markdown
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
REPORT_BASENAME = "SUOL2500321_ChanJingYi_BCL1213_Dec2026_Report"
MD_PATH = ROOT / f"{REPORT_BASENAME}.md"
HTML_PATH = ROOT / f"{REPORT_BASENAME}.html"
PDF_PATH = ROOT / f"{REPORT_BASENAME}.pdf"

source = MD_PATH.read_text(encoding="utf-8")
pages = source.split("<!-- page -->")


def convert_mermaid_blocks(html_text: str) -> str:
    pattern = re.compile(r'<pre><code class="language-mermaid">(.*?)</code></pre>', re.DOTALL)

    def repl(match):
        code = html_lib.unescape(match.group(1))
        return f'<div class="mermaid">{code}</div>'

    return pattern.sub(repl, html_text)


sections = []
for i, text in enumerate(pages):
    content = markdown.markdown(text, extensions=["extra", "sane_lists", "tables", "fenced_code"])
    content = convert_mermaid_blocks(content)
    content = content.replace("<p><em>Figure ", '<p class="caption"><em>Figure ')
    content = content.replace("<p><em>Table ", '<p class="table-caption"><em>Table ')
    cls = "cover" if i == 0 else ""
    sections.append(f'<section class="page {cls}">{content}</section>')

css = """
* { box-sizing: border-box; }
body {
  margin: 0;
  color: #202A34;
  font-family: Arial, Helvetica, sans-serif;
  font-size: 11pt;
  line-height: 1.5;
  background: #FFFFFF;
}
.page { break-before: page; }
.page:first-child { break-before: auto; }
h1 {
  font-size: 17pt;
  color: #173D57;
  margin: 0 0 4.5mm;
  line-height: 1.22;
  border-bottom: 1px solid #B8C7D3;
  padding-bottom: 2.2mm;
  break-after: avoid;
}
h2 {
  font-size: 12.5pt;
  color: #173D57;
  margin: 5mm 0 2.2mm;
  line-height: 1.3;
  break-after: avoid;
}
h3 {
  font-size: 11pt;
  color: #173D57;
  margin: 3.5mm 0 1.5mm;
  line-height: 1.3;
  break-after: avoid;
}
p { margin: 0 0 3.2mm; orphans: 3; widows: 3; text-align: left; }
a { color: #173D57; overflow-wrap: anywhere; text-decoration: none; }
ul, ol { margin: 0 0 3.2mm 5mm; padding-left: 4mm; }
li { margin-bottom: 1.2mm; }
table {
  width: 100%;
  border-collapse: collapse;
  margin: 2.5mm 0 4mm;
  font-size: 9.6pt;
  line-height: 1.4;
  break-inside: avoid;
}
thead th {
  background: #FFFFFF;
  color: #173D57;
  font-weight: bold;
  text-align: left;
  padding: 2.2mm 2.8mm;
  border: 1px solid #C6D2DC;
  border-bottom: 2px solid #173D57;
}
tbody td {
  padding: 2mm 2.8mm;
  border: 1px solid #C6D2DC;
  vertical-align: top;
}
tbody tr:nth-child(even) { background: #FFFFFF; }
code {
  font-family: "Menlo", "Consolas", monospace;
  font-size: 9.4pt;
  background: transparent;
  padding: 0.2mm 0.8mm;
  border-radius: 3px;
  color: #173D57;
}
pre {
  background: #FFFFFF;
  border: 1px solid #C6D2DC;
  border-radius: 6px;
  padding: 2.8mm 3.4mm;
  margin: 2.5mm 0 3.5mm;
  overflow-x: hidden;
  white-space: pre-wrap;
  word-break: break-word;
  font-size: 8.6pt;
  line-height: 1.38;
  break-inside: avoid;
}
pre code { background: transparent; padding: 0; color: #202A34; font-size: 8.6pt; }
.figure-card {
  background: #FFFFFF;
  border: 1px solid #D0D7DE;
  border-radius: 8px;
  padding: 2.6mm;
  margin: 2.5mm 0 3.5mm;
  text-align: center;
  break-inside: avoid;
}
.figure-card img {
  display: block;
  max-width: 100%;
  max-height: 102mm;
  width: auto;
  height: auto;
  margin: 0 auto 1.8mm;
  border: 1px solid #D8E2EB;
  border-radius: 4px;
}
.figure-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 3.2mm;
  margin: 2.5mm 0 3.5mm;
  break-inside: avoid;
}
.figure-grid .figure-card { margin: 0; padding: 2mm; }
.figure-grid .figure-card img { max-height: 66mm; }
p.caption, .figure-card .cap {
  font-size: 8.9pt;
  line-height: 1.35;
  color: #4B5B68;
  margin: 0;
  text-align: left;
}
p.table-caption {
  font-size: 9.2pt;
  color: #4B5B68;
  margin: -1.5mm 0 3.5mm;
  text-align: left;
}
.mermaid {
  background: #FFFFFF;
  border: 1px solid #D0D7DE;
  border-radius: 8px;
  padding: 8px;
  margin: 3mm 0 3.5mm;
  text-align: center;
  break-inside: avoid;
}
.mermaid svg { max-width: 100%; height: auto; }
.decl-box {
  background: #FFFFFF;
  border: 1px solid #D0D7DE;
  border-radius: 8px;
  padding: 4.5mm 5.5mm;
  margin: 4mm 0;
  break-inside: avoid;
}
.cover { padding: 22mm 4mm 0; }
.cover h1 { font-size: 30pt; letter-spacing: -0.6px; border: 0; margin: 0; padding: 0; line-height: 1.15; }
.cover h2 { font-size: 16pt; font-weight: normal; line-height: 1.35; margin: 5mm 0 12mm; max-width: 155mm; color: #2C4A60; }
.cover .kicker { color: #173D57; font-size: 11.5pt; font-weight: bold; letter-spacing: 0.6px; text-transform: uppercase; margin-bottom: 10mm; }
.cover .meta-block { margin-bottom: 7mm; line-height: 1.75; }
.cover hr { border: 0; border-top: 1px solid #B8C7D3; margin: 6mm 0; }
"""

document = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>BCL1213 Operating Systems Practical Assessment Report</title>
<style>{css}</style>
<script type="module">
  import mermaid from 'https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs';
  mermaid.initialize({{
    startOnLoad: true,
    theme: 'base',
    themeVariables: {{
      primaryColor: '#FFFFFF',
      primaryTextColor: '#173D57',
      primaryBorderColor: '#173D57',
      lineColor: '#5B6C7B',
      fontFamily: 'Arial, sans-serif'
    }}
  }});
</script>
</head>
<body>{"".join(sections)}</body>
</html>"""

HTML_PATH.write_text(document, encoding="utf-8")

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True)
    page = browser.new_page()
    page.goto(HTML_PATH.as_uri(), wait_until="networkidle")
    if page.locator(".mermaid").count() > 0:
        page.wait_for_selector(".mermaid svg", timeout=15000)
    page.evaluate("document.fonts.ready")
    page.locator("img").evaluate_all("(imgs) => Promise.all(imgs.map(i => i.decode()))")
    page.pdf(
        path=str(PDF_PATH),
        format="A4",
        print_background=True,
        margin={"top": "19mm", "right": "20mm", "bottom": "20mm", "left": "20mm"},
        display_header_footer=True,
        header_template=(
            '<div style="width:100%;margin:0 20mm;font-family:Arial;font-size:8px;color:#5B6C7B;'
            'border-bottom:1px solid #C6D1D9;padding-bottom:4px">'
            'BCL1213 - OPERATING SYSTEMS'
            '<span style="float:right">PRACTICAL ASSESSMENT REPORT</span></div>'
        ),
        footer_template=(
            '<div style="width:100%;margin:0 20mm;font-family:Arial;font-size:8px;color:#5B6C7B;'
            'border-top:1px solid #C6D1D9;padding-top:5px">'
            'Chan Jing Yi | SUOL2500321'
            '<span style="float:right"><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>'
        ),
    )
    browser.close()

print(f"Rendered: {PDF_PATH}")
