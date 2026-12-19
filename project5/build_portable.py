from pathlib import Path
import json
root=Path(__file__).resolve().parent
data={k:json.loads((root/f).read_text()) for k,f in [('cases','cases.json'),('result','evidence/case.json')]}
html=(root/'portable.html').read_text().replace('@@DATA@@',json.dumps(data).replace('<','\\u003c'))
(root/'Signal_Desk.html').write_text(html)
