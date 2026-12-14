from pathlib import Path
from textwrap import dedent

import markdown
from playwright.sync_api import sync_playwright

base = Path(__file__).resolve().parents[1]
stem = "20261214_ChanJingYi_SUOL2500321_BCL1333_Final_Assessment"
source = base / f"{stem}.md"
preview = base / "report_sources" / f"{stem}.html"
pdf = base / f"{stem}.pdf"

styles = """
body { font: 11pt/1.5 Arial, sans-serif; color: #202A34; margin: 0; }
h1, h2, a { color: #173D57; }
h1 { font-size: 34pt; line-height: 1.12; max-width: 150mm; margin: 48mm 0 5mm; }
h2 { font-size: 17pt; line-height: 1.25; margin: 0 0 3.3mm; padding-bottom: 1.3mm;
     border-bottom: 1px solid #B8C7D3; break-after: avoid; }
h2:not(:first-child) { margin-top: 5mm; }
.page-break + h2 { margin-top: 0; }
p { margin: 0 0 3.2mm; orphans: 3; widows: 3; }
.cover-subtitle { font-size: 18pt; color: #416175; }
.cover-details { margin-top: 20mm; border-top: 1px solid #B8C7D3; padding-top: 5mm; }
.cover-details p { margin-bottom: 6mm; }
.page-break { break-before: page; }
code { font: 0.90em "Courier New", monospace; color: #173D57; }
figure { margin: 3.4mm auto; border: 1px solid #BBC7D2; background: #F7F9FC;
         padding: 2.3mm; break-inside: avoid; }
figure img { display: block; width: 100%; max-height: 74mm; object-fit: contain; }
figure.wide img { max-height: 56mm; }
figcaption { margin-top: 1.5mm; color: #425467; font-size: 9pt; line-height: 1.35; }
table { border-collapse: collapse; width: 100%; font-size: 10pt; line-height: 1.35;
        margin: 3.3mm 0; break-inside: avoid; }
th, td { border-bottom: 1px solid #D8E1E8; padding: 1.55mm 2mm; vertical-align: top; }
th { background: #EAF0F5; color: #173D57; text-align: left; }
td:first-child { min-width: 28mm; }
tbody tr:nth-child(even) { background: #F7F9FC; }
.ref { margin: 0 0 4mm; padding-left: 7mm; text-indent: -7mm; overflow-wrap: anywhere; }
"""

body = markdown.markdown(source.read_text(encoding="utf-8"), extensions=["tables"])
preview.write_text(
    f'<!doctype html><html lang="en"><head><meta charset="utf-8">'
    f'<base href="../"><title>Multithreaded Task Processing System</title>'
    f'<style>{styles}</style></head><body>{body}</body></html>',
    encoding="utf-8",
)

def page_furniture(left, right, border):
    return dedent(f"""
        <div style="width:100%;padding:0 20mm;font:8.5pt Arial;color:#425467">
          <div style="display:flex;justify-content:space-between;
                      border-{border}:1px solid #B8C7D3;padding:3pt 0">
            <span>{left}</span><span>{right}</span>
          </div>
        </div>
    """)

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(
        executable_path="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    )
    page = browser.new_page()
    page.goto(preview.as_uri(), wait_until="load")
    page.evaluate("document.fonts.ready")
    dimensions = page.locator("figure img").evaluate_all("(images) => images.map(i => i.naturalWidth)")
    if len(dimensions) != 6 or not all(dimensions):
        raise RuntimeError(f"Missing report evidence: {dimensions}")
    page.pdf(
        path=pdf,
        format="A4",
        print_background=True,
        display_header_footer=True,
        header_template=page_furniture("BCL1333 System Fundamentals", "Final Assessment", "bottom"),
        footer_template=page_furniture(
            "Chan Jing Yi (SUOL2500321)",
            'Page <span class="pageNumber"></span> of <span class="totalPages"></span>',
            "top",
        ),
        margin={"top": "19mm", "right": "20mm", "bottom": "20mm", "left": "20mm"},
    )
    browser.close()
