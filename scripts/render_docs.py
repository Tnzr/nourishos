from pathlib import Path
import markdown, shutil, subprocess, re, sys

ROOT = Path(__file__).resolve().parents[1]
DOCS = [
    (ROOT/'docs/whitepaper/nourishos-whitepaper.md', 'NourishOS White Paper'),
    (ROOT/'docs/business-plan/nourishos-business-plan.md', 'NourishOS Business Plan'),
    (ROOT/'docs/development-plan/nourishos-development-plan.md', 'NourishOS Development Plan'),
]

CSS = r'''
@page { size: Letter; margin: 0.68in 0.72in; }
* { box-sizing: border-box; }
body { font-family: Inter, DejaVu Sans, Arial, sans-serif; color:#18352c; line-height:1.48; font-size:10.4pt; margin:0; }
main { max-width: 7.3in; margin: 0 auto; }
h1 { color:#123c30; font-size:25pt; line-height:1.12; border-bottom:4px solid #a8c256; padding-bottom:0.18in; margin:0 0 0.28in; }
h2 { color:#215f4a; font-size:16pt; margin:0.3in 0 0.1in; border-bottom:1px solid #d7e5d9; padding-bottom:3px; break-after:avoid; }
h3 { color:#2e7d5b; font-size:12.5pt; margin:0.22in 0 0.06in; break-after:avoid; }
p { margin: 0.08in 0 0.11in; }
a { color:#2e6f8e; text-decoration:none; }
ul,ol { margin-top:0.05in; }
li { margin-bottom:0.035in; }
table { width:100%; border-collapse:collapse; font-size:8.7pt; margin:0.13in 0 0.18in; break-inside:auto; }
th { background:#e6f0e8; color:#17352b; font-weight:700; }
th,td { border:1px solid #b7c8bc; padding:5px 6px; vertical-align:top; }
tr { break-inside:avoid; }
img { display:block; max-width:100%; max-height:5.7in; object-fit:contain; margin:0.14in auto 0.05in; break-inside:avoid; }
em { color:#52665c; }
blockquote { border-left:4px solid #a8c256; padding-left:0.15in; margin-left:0; color:#465c52; }
code { font-family:DejaVu Sans Mono, monospace; font-size:8.5pt; background:#f1f3ed; padding:1px 3px; border-radius:3px; }
pre { background:#102820; color:#f7f5ed; padding:0.12in; border-radius:6px; overflow-wrap:anywhere; white-space:pre-wrap; font-size:7.8pt; break-inside:avoid; }
pre code { background:transparent; color:inherit; padding:0; }
hr { border:0; border-top:1px solid #cbd8ce; margin:0.22in 0; }
.cover { height:8.7in; display:flex; flex-direction:column; justify-content:center; page-break-after:always; }
.cover .brand { color:#2e7d5b; font-size:13pt; font-weight:700; letter-spacing:.08em; text-transform:uppercase; }
.cover h1 { border:0; font-size:31pt; margin:0.3in 0 0.18in; max-width:6.5in; }
.cover .subtitle { font-size:15pt; color:#52665c; max-width:6.1in; }
.cover .meta { margin-top:1.1in; color:#52665c; font-size:10pt; }
.cover .rule { height:5px; width:2.1in; background:#a8c256; margin-top:0.3in; }
h1:first-child { break-before:auto; }
h2,h3 { page-break-after:avoid; }
img + em, img + p em { font-size:8.8pt; }
'''

def render(md_path: Path, title: str):
    md = md_path.read_text(encoding='utf-8')
    body = markdown.markdown(md, extensions=['tables','fenced_code','toc','sane_lists'])
    subtitle = 'Food Sovereignty Intelligence Platform'
    html = f'''<!doctype html><html><head><meta charset="utf-8"><title>{title}</title><style>{CSS}</style></head><body>
    <section class="cover"><div class="brand">NourishOS</div><h1>{title}</h1><div class="subtitle">{subtitle}</div><div class="rule"></div><div class="meta">Hackathon documentation edition · December 5, 2026<br>Prepared for community, government and economic-development stakeholders</div></section>
    <main>{body}</main></body></html>'''
    html_path = md_path.with_suffix('.html')
    html_path.write_text(html, encoding='utf-8')
    pdf_path = md_path.parent / (md_path.stem.replace('nourishos-','NourishOS-').replace('-', '-').title().replace('-', '-') + '.pdf')
    # cleaner exact filenames
    names = {
      'nourishos-whitepaper':'NourishOS-White-Paper.pdf',
      'nourishos-business-plan':'NourishOS-Business-Plan.pdf',
      'nourishos-development-plan':'NourishOS-Development-Plan.pdf',
    }
    pdf_path = md_path.parent / names.get(md_path.stem, md_path.stem + '.pdf')
    chrome = shutil.which('google-chrome') or shutil.which('chrome') or shutil.which('chromium') or shutil.which('chromium-browser')
    local_chrome = Path.home()/'.local/bin/google-chrome'
    if chrome is None and local_chrome.exists():
        chrome = str(local_chrome)
    if chrome is None:
        raise RuntimeError('Chrome or Chromium is required to render PDFs')
    cmd=[chrome,'--headless','--disable-gpu','--no-sandbox','--no-pdf-header-footer',f'--print-to-pdf={pdf_path}',html_path.as_uri()]
    subprocess.run(cmd,check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    print(pdf_path)

for doc,title in DOCS:
    render(doc,title)
