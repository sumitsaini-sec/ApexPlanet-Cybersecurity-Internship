"""Read saved exercise data. Each second is relative to the fictional delivery."""
import json,sys
from pathlib import Path
from engine import CASES, STEPS
data=json.loads((Path(__file__).parent/'evidence/case.json').read_text())
view=sys.argv[1]
if view=='labels':
    for c in CASES:
        print(f"{c['id']} | {c['topic']:31} | {c['answer']}")
elif view=='signals':
    for c in CASES:
        print(c['id'],'|',', '.join(c['signals']) or 'no annotated signals')
elif view=='history':
    for row in data['action']:
        print(row['phase'],row['previous'][:12],'->',row['digest'][:12])
elif view=='summary':
    for stage,snapshot in zip(['Initial']+STEPS,data['snapshots']):
        print(f'{stage:10}',*(f"{f}: {sum(m['folder']==f for m in snapshot)}" for f in ('Inbox','Quarantine','Removed')))
elif view=='review':
    case=data['action']
    print('IR-005 | scripted scenario times')
    print('First report to detection:',case[0]['sec']-60,'seconds')
    print('Detection to containment:',case[1]['sec']-case[0]['sec'],'seconds')
    print('Detection to recovery:',case[3]['sec']-case[0]['sec'],'seconds')
    print('Final state:',data['incident'][0]['phase'])
else:
    raise SystemExit('Unknown view')
