"""Run fixed, benign HTTP regression cases against an ephemeral local notebook."""
import http.client, json, re, sys, csv
from html.parser import HTMLParser
from urllib.parse import urlencode
from pathlib import Path
from app import serve

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'evidence'

class Labels(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags=[]
    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)

class Client:
    def __init__(self,port):
        self.port=port
        self.cookie=''
        self.token=''
    def call(self,path='/',data=None,extra=None):
        conn=http.client.HTTPConnection('127.0.0.1',self.port,timeout=3)
        headers={'Cookie':self.cookie}
        if data is not None:
            headers['Content-Type']='application/x-www-form-urlencoded'
        headers.update(extra or {})
        conn.request('GET' if data is None else 'POST',path,data,headers)
        r=conn.getresponse()
        self.body=r.read().decode()
        self.headers=dict(r.getheaders())
        self.status=r.status
        conn.close()
        if 'Set-Cookie' in self.headers:
            self.cookie=self.headers['Set-Cookie'].split(';')[0]
        token=re.search('name="csrf" value="([^"]+)"',self.body)
        if token:
            self.token=token[1]
        return self.status
    def save(self,title,token=None,extra=None):
        return self.call('/notes',urlencode({'title':title,'csrf':self.token if token is None else token}),extra)
    def search(self,title):
        return self.call('/?'+urlencode({'q':title}))

def run():
    rows=[]
    with serve() as port:
        a,b=Client(port),Client(port)
        def check(group,label,want,ok=True):
            result=a.status==want and bool(ok)
            rows.append(dict(group=group,case=label,expected=want,observed=a.status,passed=result))
            print(f'{"PASS" if result else "FAIL"} | {group:8} | {a.status} | {label}')
        a.call()
        headers=a.headers.copy()
        check('Session','HttpOnly and strict same-site cookie',200,all(t in headers['Set-Cookie'] for t in ('HttpOnly','SameSite=Strict')))
        b.call()
        check('Session','Two independent sessions',200,b.status==200 and b.cookie and b.token and a.cookie!=b.cookie and a.token!=b.token)
        a.save("O'Brien")
        check('SQL','Apostrophe accepted as data',201)
        a.search("O'Brien")
        check('SQL','Exact lookup returns one title',200,'<li>O&#x27;Brien</li>' in a.body and '1 results' in a.body)
        a.search('%')
        check('SQL','Percent sign treated literally',200,'0 results' in a.body)
        b.save('Blue notebook')
        a.search('Blue notebook')
        check('SQL','Second session title stays private',200,b.status==201 and '0 results' in a.body)
        marker='<em>blue</em>'
        a.search(marker)
        def encoded():
            parser=Labels()
            parser.feed(a.body)
            return 'em' not in parser.tags and '&lt;em&gt;blue&lt;/em&gt;' in a.body
        check('XSS','Reflected marker stays text',200,encoded())
        a.save(marker)
        check('XSS','Store inert formatting marker',201)
        a.call()
        check('XSS','Stored marker creates no HTML element',200,encoded() and '<li>&lt;em&gt;blue&lt;/em&gt;</li>' in a.body)
        a.save(' '*3)
        check('XSS','Blank title rejected',422)
        a.save('x'*81)
        check('XSS','Length limit enforced',422)
        a.call('/notes')
        check('CSRF','Read method cannot create a note',405)
        a.call('/notes','title=Unwanted')
        check('CSRF','Missing field rejected',400)
        a.save('Unwanted','')
        check('CSRF','Empty token rejected',403)
        b.call()
        a.save('Unwanted',b.token)
        check('CSRF','Different session token rejected',403)
        a.save('Unwanted',extra={'Origin':'https://other.invalid'})
        check('CSRF','Foreign origin rejected',403)
        old=a.token
        a.save('Approved')
        check('CSRF','Valid write accepted',201)
        a.save('Unwanted',old)
        check('CSRF','Used token rejected',403)
        a.call()
        check('CSRF','Only approved change persisted',200,'Unwanted' not in a.body and a.body.count('<li>Approved</li>')==1 and '3 results' in a.body and a.token!=old)
        for name,want,label in [('privacy',200,'Known help topic'),('missing',404,'Unknown topic denied'),('notes.txt',404,'Filename denied'),('https://example.invalid',404,'Remote identifier denied')]:
            a.call('/guide?'+urlencode({'id':name}))
            check('Guides',label,want)
        a.call('/guide?id=privacy&id=retention')
        check('Guides','Ambiguous key denied',404)
        a.call('/notes','title=a&title=b&csrf=none')
        check('Request','Duplicate field rejected',400)
        a.call('/notes','{}',{'Content-Type':'application/json'})
        check('Request','Unexpected media type rejected',415)
        a.call('/',extra={'Host':'other.invalid'})
        check('Request','Unrecognized host rejected',400)
        a.call('/notes','z'*2049)
        check('Request','Oversize request rejected',413)
        required={'Content-Security-Policy':"default-src 'none'",'X-Frame-Options':'DENY',
                  'X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer',
                  'Permissions-Policy':'camera=()','Cache-Control':'no-store',
                  'Cross-Origin-Resource-Policy':'same-origin'}
        a.call()
        for k,v in required.items():
            check('Headers',k,200,v in a.headers.get(k,''))
        public={k:a.headers[k] for k in required if k in a.headers}
        a.call('/absent')
        check('Headers','Error page carries same controls',404,all(v in a.headers.get(k,'') for k,v in required.items()))
    OUT.mkdir(exist_ok=True)
    (OUT/'results.json').write_text(json.dumps(rows,indent=2))
    (OUT/'headers.json').write_text(json.dumps(public,indent=2))
    with (OUT/'results.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    print(sum(r['passed'] for r in rows),'of',len(rows),'passed | local server closed')
    if not all(r['passed'] for r in rows):
        raise SystemExit(1)

if __name__=='__main__':
    if len(sys.argv)==1:
        run()
    else:
        rows=json.loads((OUT/'results.json').read_text())
        selected=[r for r in rows if r['group'].lower()==sys.argv[1].lower()]
        if not selected:
            raise SystemExit('Unknown test group')
        for r in selected:
            print(f'{"PASS" if r["passed"] else "FAIL"} | expected {r["expected"]} | got {r["observed"]} | {r["case"]}')
