"""Build an offline report using fixed evidence from this project."""
from pathlib import Path
import json
root=Path(__file__).resolve().parent
data={key:json.loads((root/'evidence'/(key+'.json')).read_text())
      for key in ['services','integrity','dynamic','static','export','triage']}
if data['static']['sha256']!=data['dynamic']['sample']:
    raise ValueError('Inconsistent sample identity')
payload=json.dumps(data).replace('<','\\u003c')
(root/'Security_Console.html').write_text((root/'template.html').read_text().replace('@@DATA@@',payload))
print('Security_Console.html | 6 evidence sources | offline')
