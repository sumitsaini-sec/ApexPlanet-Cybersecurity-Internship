"""Offline response engine. All times are scenario offsets, not measured latencies."""
import csv, hashlib, json, sqlite3, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'evidence'
CASES=json.loads((ROOT/'cases.json').read_text())
STEPS=['Detect','Contain','Eradicate','Recover','Close']
OFFSETS=[90,150,240,360,480]
SCHEMA="""
CREATE TABLE message(id TEXT PRIMARY KEY, recipient TEXT, domain TEXT, signals INTEGER, folder TEXT);
CREATE TABLE event(id INTEGER PRIMARY KEY, sec INTEGER, mid TEXT REFERENCES message(id), kind TEXT);
CREATE TABLE incident(id TEXT PRIMARY KEY, phase TEXT);
CREATE TABLE affected(cid TEXT REFERENCES incident(id),mid TEXT REFERENCES message(id),PRIMARY KEY(cid,mid));
CREATE TABLE action(seq INTEGER PRIMARY KEY,cid TEXT REFERENCES incident(id),sec INTEGER,phase TEXT,detail TEXT,previous TEXT,digest TEXT);
CREATE TABLE blocked(domain TEXT PRIMARY KEY);
"""
def fingerprint(*args):
    return hashlib.sha256(json.dumps(args,separators=(',',':')).encode()).hexdigest()

def chain_valid(rows):
    prev='0'*64
    for idx,row in enumerate(rows,1):
        if row['seq']!=idx or row['previous']!=prev or row['digest']!=fingerprint(idx,row['cid'],row['sec'],row['phase'],row['detail'],prev):
            return False
        prev=row['digest']
    return True

class Exercise:
    def __init__(self):
        self.db=sqlite3.connect(':memory:')
        self.db.row_factory=sqlite3.Row
        self.db.execute('PRAGMA foreign_keys=ON')
        self.db.executescript(SCHEMA)
        self.seed()

    def seed(self):
        with self.db as db:
            for i,c in enumerate(CASES):
                db.execute('INSERT INTO message VALUES (?,?,?,?,?)',(c['id'],c['recipient'],c['domain'],len(c['signals']),'Inbox'))
                db.execute("INSERT INTO event(sec,mid,kind) VALUES (?,?, 'delivery')",(i*5,c['id']))
            db.executemany('INSERT INTO event(sec,mid,kind) VALUES (?,?,?)',
                           [(45,'M04','preview'),(60,'M02','report'),(75,'M07','report')])

    def rows(self,table):
        if table not in ('message','event','incident','affected','action','blocked'):
            raise ValueError('Unknown table')
        return [dict(r) for r in self.db.execute('SELECT * FROM '+table+' ORDER BY rowid')]

    def candidates(self,threshold=2):
        if threshold not in (1,2,3,4):
            raise ValueError('Use a threshold from 1 to 4')
        return [r[0] for r in self.db.execute("""
        SELECT m.id FROM message m
        WHERE m.signals>=? AND EXISTS (
            SELECT 1 FROM event e JOIN message s ON s.id=e.mid
            WHERE e.kind='report' AND s.domain=m.domain AND e.sec<=90)
        ORDER BY m.id""",(threshold,))]

    def metrics(self,threshold=2):
        selected=set(self.candidates(threshold))
        truth={c['id'] for c in CASES if c['answer']=='Report'}
        tp=len(selected & truth)
        return dict(threshold=threshold,selected=sorted(selected),tp=tp,fp=len(selected-truth),
                    fn=len(truth-selected),tn=len(CASES)-len(selected|truth),
                    precision=round(tp/len(selected),3) if selected else None,recall=round(tp/len(truth),3))

    def permits(self,domain):
        return not self.db.execute('SELECT 1 FROM blocked WHERE domain=?',(domain,)).fetchone()

    def advance(self,phase):
        previous=self.rows('action')
        k=len(previous)
        if k>=len(STEPS) or STEPS[k]!=phase or not chain_valid(previous):
            raise ValueError('Invalid sequence or damaged action history')
        sec=OFFSETS[k]
        cid='IR-005'
        with self.db as db:
            if k==0:
                ids=self.candidates()
                if not ids:
                    raise ValueError('No correlated evidence')
                db.execute('INSERT INTO incident VALUES (?,?)',(cid,phase))
                db.executemany('INSERT INTO affected VALUES (?,?)',[(cid,x) for x in ids])
                detail='Correlated '+', '.join(ids)+' with reported sender domains'
            else:
                db.execute('UPDATE incident SET phase=? WHERE id=?',(phase,cid))
                ids=[r['mid'] for r in self.rows('affected')]
                if k==1:
                    db.execute("INSERT INTO blocked SELECT DISTINCT domain FROM message WHERE id IN (SELECT mid FROM affected)")
                    db.execute("UPDATE message SET folder='Quarantine' WHERE id IN (SELECT mid FROM affected)")
                    detail=f'{len(ids)} messages quarantined and one simulated sender domain blocked'
                elif k==2:
                    if sum(r['folder']=='Quarantine' for r in self.rows('message'))!=len(ids):
                        raise ValueError('Containment incomplete')
                    db.execute("UPDATE message SET folder='Removed' WHERE id IN (SELECT mid FROM affected)")
                    detail='Quarantined copies removed from active mailboxes. Audit records kept'
                elif k==3:
                    if self.permits('notice.invalid') or not self.permits('team.example'):
                        raise ValueError('Delivery policy check failed')
                    if any((r['folder']=='Removed')!=(r['id'] in ids) for r in self.rows('message')):
                        raise ValueError('Mailbox check failed')
                    db.executemany('INSERT INTO event(sec,mid,kind) VALUES (?,?,?)',
                                   [(sec,'M02','replay denied'),(sec,'M01','control permitted')])
                    detail='Replay denied, trusted control permitted and five inbox items preserved'
                else:
                    if [x['kind'] for x in self.rows('event')[-2:]]!=['replay denied','control permitted']:
                        raise ValueError('Recovery proof missing')
                    detail='Simulation closed after verification. Retain evidence for review'
            prev=previous[-1]['digest'] if previous else '0'*64
            digest=fingerprint(k+1,cid,sec,phase,detail,prev)
            db.execute('INSERT INTO action VALUES (?,?,?,?,?,?,?)',(k+1,cid,sec,phase,detail,prev,digest))
        return detail

def run():
    x=Exercise()
    snapshots=[x.rows('message')]
    for phase in STEPS:
        print(f'{phase:10} | {x.advance(phase)}')
        snapshots.append(x.rows('message'))
    results={k:x.rows(k) for k in ('event','message','affected','action','blocked','incident')}
    results.update(metrics=[x.metrics(i) for i in range(1,5)],snapshots=snapshots)
    if not chain_valid(results['action']) or x.db.execute('PRAGMA foreign_key_check').fetchall():
        raise RuntimeError('Invalid evidence')
    OUT.mkdir(exist_ok=True)
    (OUT/'case.json').write_text(json.dumps(results,indent=2)+'\n')
    for k in ('event','action','message','metrics'):
        with (OUT/(k+'.csv')).open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=results[k][0],lineterminator='\n')
            w.writeheader()
            for row in results[k]:
                out=dict(row)
                if 'selected' in out:out['selected']=' '.join(out['selected'])
                w.writerow(out)
    x.db.close()
    print('PASS | action chain and relational integrity verified')
    return results

if __name__=='__main__':
    mode=sys.argv[1] if len(sys.argv)>1 else 'run'
    if mode=='run':run()
    elif mode=='metrics':
        for i in range(1,5):
            m=Exercise().metrics(i)
            print('Threshold',i,'| TP',m['tp'],'FP',m['fp'],'FN',m['fn'],'TN',m['tn'],'| recall',m['recall'])
    elif mode=='verify':
        rows=json.loads((OUT/'case.json').read_text())['action']
        if [r['phase'] for r in rows]!=STEPS or not chain_valid(rows):
            raise SystemExit('FAIL | action history')
        print('PASS | five linked actions in order')
        print('Final SHA-256',rows[-1]['digest'])
    elif mode=='timeline':
        case=json.loads((OUT/'case.json').read_text())
        records=[(e['sec'],e['mid'],e['kind']) for e in case['event']]
        records.extend((a['sec'],'IR-005',a['phase']) for a in case['action'])
        for s,mid,label in sorted(records):
            print(f'+{s//60:02}:{s%60:02} | {mid:7} | {label}')
    else:raise SystemExit('Unknown view')
