from pathlib import Path
import re
import markdown
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
NAME = 'ChanJingYi_SUOL2500321_Final Assignment'
MD_PATH = ROOT / f'{NAME}.md'
HTML_PATH = ROOT / f'{NAME}.html'
PDF_PATH = ROOT / f'{NAME}.pdf'

source = MD_PATH.read_text(encoding='utf-8')
pages = source.split('<!-- page -->')

def convert_mermaid_blocks(html_text: str) -> str:
    pattern = re.compile(r'<pre><code class="language-mermaid">(.*?)</code></pre>', re.DOTALL)
    def repl(match):
        import html as h
        code = h.unescape(match.group(1))
        return f'<div class="mermaid">{code}</div>'
    return pattern.sub(repl, html_text)

sections = []
for i, text in enumerate(pages):
    content = markdown.markdown(text, extensions=['extra', 'sane_lists'])
    content = convert_mermaid_blocks(content)
    content = content.replace('<p><em>Figure ', '<p class="caption"><em>Figure ')
    sections.append(f'<section class="page {"cover" if i == 0 else ""}">{content}</section>')

css = '''
*{box-sizing:border-box}
body{margin:0;color:#202a34;font-family:Arial,sans-serif;font-size:11pt;line-height:1.5;background:#fff}
.page{break-before:page}.page:first-child{break-before:auto}
h1{font-size:17pt;color:#173d57;margin:0 0 4.5mm;line-height:1.22;border-bottom:1px solid #b8c7d3;padding-bottom:2.5mm}
h2{font-size:12.5pt;color:#173d57;margin:4.5mm 0 2.2mm;line-height:1.3;break-after:avoid}
h3{font-size:11pt;color:#173d57;margin:3mm 0 1.5mm;line-height:1.3;break-after:avoid}
p{margin:0 0 3mm;orphans:3;widows:3}
a{color:#173d57;overflow-wrap:anywhere;text-decoration:none}
.mermaid{background:#f7f9fc;border:1px solid #bbc7d2;border-radius:8px;padding:10px;margin:3mm 0;text-align:center;break-inside:avoid}
.mermaid svg{max-width:100%;height:auto}
.screenshot-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:3.5mm;margin:2.5mm 0 2mm;break-inside:avoid}
.screenshot-grid.two-col{grid-template-columns:repeat(2,1fr);max-width:120mm;margin-left:auto;margin-right:auto}
.screenshot-grid.single-col{grid-template-columns:1fr;max-width:58mm;margin-left:auto;margin-right:auto}
.shot{background:#f7f9fc;border:1px solid #bbc7d2;border-radius:8px;padding:2mm;text-align:center}
.shot img{display:block;max-height:74mm;width:auto;max-width:100%;height:auto;border-radius:4px;border:1px solid #dce5ed;margin:0 auto 1.5mm}
p.caption{font-size:8.8pt;line-height:1.35;color:#4b5b68;margin:0 0 3mm;text-align:left}
.cover{padding:30mm 4mm 0}
.cover h1{font-size:34pt;letter-spacing:-1px;border:0;margin:0;padding:0}
.cover h2{font-size:18pt;font-weight:normal;line-height:1.35;margin:5mm 0 14mm;max-width:145mm}
.cover p{line-height:1.8;margin-bottom:8mm}
.cover p:first-of-type{color:#173d57;font-size:13pt;margin-bottom:18mm}
'''

document = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Where Did My Money Go? - Final Assessment Report</title>
<style>{css}</style>
<script type="module">
  import mermaid from 'https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs';
  mermaid.initialize({{ startOnLoad: true, theme: 'base', themeVariables: {{ primaryColor: '#f7f9fc', primaryTextColor: '#173d57', primaryBorderColor: '#173d57', lineColor: '#5b6c7b', fontFamily: 'Arial, sans-serif' }} }});
</script>
</head>
<body>{''.join(sections)}</body>
</html>'''

HTML_PATH.write_text(document, encoding='utf-8')

with sync_playwright() as p:
    browser = p.chromium.launch(channel='chrome', headless=True)
    page = browser.new_page()
    page.goto(HTML_PATH.as_uri(), wait_until='networkidle')
    page.wait_for_selector('.mermaid svg', timeout=15000)
    page.evaluate('document.fonts.ready')
    page.locator('img').evaluate_all('(imgs) => Promise.all(imgs.map(i => i.decode()))')
    page.pdf(
        path=str(PDF_PATH),
        format='A4',
        print_background=True,
        margin={'top': '19mm', 'right': '20mm', 'bottom': '20mm', 'left': '20mm'},
        display_header_footer=True,
        header_template='<div style="width:100%;margin:0 20mm;font-family:Arial;font-size:8px;color:#5b6c7b;border-bottom:1px solid #c6d1d9;padding-bottom:4px">BCL2344 - WEB AND MOBILE DEVELOPMENT<span style="float:right">FINAL ASSESSMENT REPORT</span></div>',
        footer_template='<div style="width:100%;margin:0 20mm;font-family:Arial;font-size:8px;color:#5b6c7b;border-top:1px solid #c6d1d9;padding-top:5px">Chan Jing Yi | SUOL2500321<span style="float:right"><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>',
    )
    browser.close()

print(f'Rendered: {PDF_PATH}')
