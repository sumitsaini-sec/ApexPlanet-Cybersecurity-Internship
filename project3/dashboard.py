"""Package saved HTTP checks into an offline, searchable report."""
import json, html
from pathlib import Path
root=Path(__file__).resolve().parent
rows=json.loads((root/'evidence/results.json').read_text())
groups=list(dict.fromkeys(r['group'] for r in rows))
cards=[]
for g in groups:
    cases=[r for r in rows if r['group']==g]
    total=len(cases)
    score=sum(r['passed'] for r in cases)
    cards.append(f'<button data-group="{html.escape(g,quote=True)}" aria-pressed="false">{html.escape(g)}<b>{score} / {total}</b><progress value="{score}" max="{total}"></progress></button>')
items=[]
for i,r in enumerate(rows,1):
    state='Pass' if r['passed'] else 'Fail'
    items.append(f"""<tr data-group="{html.escape(r['group'],quote=True)}" data-state="{state}"><td>{i:02}</td>
    <td>{html.escape(r['group'])}</td><td>{html.escape(r['case'])}</td>
    <td>{int(r['expected'])}</td><td>{int(r['observed'])}</td><td><span>{state}</span></td></tr>""")
page=(root/'view.html').read_text()
page=page.replace('@@CARDS@@',''.join(cards)).replace('@@ROWS@@',''.join(items))
page=page.replace('@@SCORE@@',str(sum(r['passed'] for r in rows))).replace('@@TOTAL@@',str(len(rows)))
(root/'Security_Dashboard.html').write_text(page)
print('Security_Dashboard.html |',len(rows),'cases |',len(groups),'groups | offline')
