"""DS-only structural extension; frozen EC2 assets remain unchanged."""
from pdf_types import PdfError

PANEL = "panel.append(block('조건', p.html.conditions, 'conditions'), block('구할 것', p.html.ask, 'ask-box'));"
REPLACEMENT = """if (p.html.conditions && p.html.conditions.replace(/<[^>]*>/g, '').replace(/&nbsp;|&#160;/g, ' ').trim()) panel.append(block('조건', p.html.conditions, 'conditions'));
  if (p.html.ask) panel.append(block('구할 것', p.html.ask, 'ask-box'));
  if (p.html.code) panel.append(block('코드', p.html.code, 'code-box'));"""


def extend(template, mode, layout="a4"):
    template=template.replace('function renderMath(root) {', """function dsDecorateCode(root) {
  for (const pre of root.querySelectorAll('pre')) {
    const code=pre.querySelector('code') || pre;
    if (code.dataset.dsWrapped) continue;
    const text=code.textContent;
    code.replaceChildren();
    for (const line of text.match(/[^\\n]*\\n|[^\\n]+$/g) || []) {
      const span=document.createElement('span'); span.className='ds-code-line';
      span.textContent=line; code.append(span);
    }
    code.dataset.dsWrapped='true';
    if (code.textContent!==text) throw new Error('Code decoration changed source');
  }
}
function renderMath(root) { dsDecorateCode(root);""")
    if template.count(PANEL) != 1:
        raise PdfError('Frozen EC2 panel extension anchor changed')
    template = template.replace(PANEL, REPLACEMENT)
    if mode == 'problems':
        anchor = "center.append(el('div', 'work'));"
        if template.count(anchor) != 1:
            raise PdfError('Frozen EC2 workspace extension anchor changed')
        template = template.replace(anchor, """const work = el('div', 'work');
  if (p.workspace_html) work.append(el('div', 'prose ds-worksheet', p.workspace_html));
  center.append(work);""")
    from pdf_code import code_css
    template=template.replace('</head>', '''<style>
.prose ol > li::before, .prose .ds-labeled > li::before { display: none; }
.prose .ds-labeled { list-style: none; padding-left: 0; }
.prose .ds-labeled > li { padding-left: 0; }
.prose .options, .prose .subquestions { margin-top: 1.5mm; display: flex; flex-direction: column; gap: 1.2mm; }
.prose .options .option > p + p, .prose .subquestions > div > p + p { margin-top: .5mm; }
.sol-step-body th, .sol-step-body td { padding: .35em .55em; }
.ds-worksheet:has(.mock-sheet) { background: transparent; padding: 4mm; }
.mock-sheet {
  --sheet-ink: #41295f; --sheet-head: #65418a; --sheet-rule: #b0a8be;
  max-width: 100%; margin: 0 auto 6mm; font-variant-numeric: tabular-nums;
}
.ds-worksheet .mock-sheet table {
  background: var(--paper); table-layout: fixed; border-collapse: separate;
  border-spacing: 0; border: .35mm solid #9587a7; border-radius: 2.5mm;
  overflow: hidden; color: #292435;
}
.mock-sheet table :is(th, td) {
  text-align: center; height: 10mm; font-size: 15pt; padding: 1mm;
  border: 0; overflow-wrap: anywhere;
}
.mock-sheet table tr > * + * { border-left: .3mm solid var(--sheet-rule); }
.mock-sheet table tr + tr > * { border-top: .3mm solid var(--sheet-rule); }
.mock-sheet:not(.mock-hash) table tr:first-child > * {
  background: var(--sheet-head); color: white; font-weight: 700; border-left-color: #a18bb9;
}
.mock-matrix, .mock-distance { width: 132mm; }
.mock-matrix table td { height: 9mm; }
.mock-matrix tr:nth-child(2n+3) td:not(:first-child) { background: #f7f5fa; }
.mock-matrix td:first-child {
  background: #eee8f7; color: var(--sheet-ink); font-weight: 700;
}
.mock-distance strong {
  display: block; margin-bottom: 2mm; color: var(--sheet-ink);
  border-left: 1mm solid var(--kind-exam); padding-left: 2mm; font-size: 13pt;
}
.mock-hash { width: 83mm; }
.mock-hash table td:first-child { width: 24mm; background: var(--sheet-head); color: white; }
.mock-hash table td { height: 12mm; }
.mock-steps table td, .mock-distance tr:last-child td { height: 16mm; }
.mock-sheet.mock-trees table tr:first-child > :last-child { background: #216967; }
.mock-trees table tr:first-child td { height: 12mm; }
.mock-trees tr:last-child td { height: 88mm; }
''' + code_css(layout) + '</style></head>')
    return template.replace('</head>', '<style>.ds-worksheet { padding: 5mm; background: var(--paper); } .ds-worksheet table, .panel table { width: 100%; border-collapse: collapse; } .panel table { margin: 2.5mm 0; } .ds-worksheet th, .ds-worksheet td { border: 1px solid #888; padding: 2mm; height: 6mm; } .panel th, .panel td { border: 1px solid #888; padding: 1.4mm 2mm; height: auto; text-align: center; } .ask-box p + p { margin-top: 1.8mm; } .ds-blank { white-space: nowrap; } .code-box pre { white-space: pre; background: var(--paper); padding: 2mm; border-radius: 1mm; margin: 0; } .code-box pre + pre { margin-top: 2mm; } .ds-source { font-size: .8em; color: #777; margin: 0 0 2mm; } .conditions p { margin: 0; } .conditions p + p, .ds-asks li + li { margin-top: 1.5mm; } .ds-asks { padding-left: 1.4em; margin: 0; } .ds-asks li { padding-left: 0; } .ds-asks li::before { display: none; } .ds-asks.ds-labeled { list-style: none; padding-left: 0; }</style></head>')


def extension_hash():
    import hashlib
    from pathlib import Path
    return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


def check_extension(report):
    if report.get('layout_extension_sha256') != extension_hash():
        raise PdfError('DS layout extension changed since build')
