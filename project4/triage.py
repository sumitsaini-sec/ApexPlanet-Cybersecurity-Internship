"""Offline analysis of invented sign-in event sequences. No login operations."""
from collections import deque
from lab import save
from pathlib import Path
import csv

FLOWS={
 'A':[(0,'failure'),(40,'success')],
 'B':[(t,'failure') for t in (0,8,16,27,45,50)],
 'C':[(t,'failure') for t in (0,5,9,18,36)]+[(52,'success')],
 'D':[(t,'failure') for t in (0,90,180,270,360)],
 'E':[(t,'failure') for t in (0,15,30,45,60)]
}

def classify(events,threshold=5,window=60):
    if threshold<1 or window<=0:
        raise ValueError('Invalid rule')
    recent=deque()
    peak=0
    previous=-1
    decision='Monitor'
    for second,outcome in events:
        if second<previous or outcome not in ('failure','success'):
            raise ValueError('Invalid event order or outcome')
        previous=second
        while recent and second-recent[0]>window:
            recent.popleft()
        if outcome=='failure':
            recent.append(second)
            peak=max(peak,len(recent))
            if peak>=threshold and decision=='Monitor':
                decision='Review'
        else:
            if len(recent)>=threshold:
                decision='Priority review'
            recent.clear()
    return peak,decision

if __name__=='__main__':
    print('SYNTHETIC | 5 failures in 60 seconds, inclusive')
    rows=[]
    with (Path(__file__).parent/'evidence/synthetic_events.csv').open('w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(['case','elapsed_seconds','outcome'])
        for label,events in FLOWS.items():
            out.writerows((label,t,state) for t,state in events)
            peak,decision=classify(events)
            print(f'Case {label} | {len(events)} events | peak {peak} | {decision}')
            rows.append(dict(case=label,events=events,peak=peak,decision=decision))
    save('triage',rows)
