"""Generate a local dashboard from the recorded evidence."""
import json, csv, html
from lab import OUT, ROOT
from review import validate

events=json.loads((OUT/'events.json').read_text())
validate(events,OUT/'messages.pcap')
rows=[]
for i,e in enumerate(events,1):
    data=bytes.fromhex(e['payload'])
    p=e['protocol'].upper()
    msg=data.splitlines()[0].decode() if p!='DNS' else 'lab.test A '+('127.0.0.1' if e['direction']=='server' else 'query')
    rows.append(f"""<tr data-proto="{p}" data-size="{len(data)}"><td>{i:02}</td><td>{p}</td><td>{e['direction']}</td><td>{html.escape(msg)}</td><td>{len(data)}</td></tr>""")
policy=list(csv.DictReader((OUT/'policy.csv').read_text().splitlines()))
metrics=''.join(f'<div>{r["phase"]} &nbsp; {r["route"]}<strong>{r["status"]}</strong></div>' for r in policy)
page="""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Task 2 | Traffic review</title>
<style>
*{box-sizing:border-box}body{background:#081827;color:#edf6ff;font:16px system-ui;margin:5% auto;max-width:1050px;padding:0 18px}header,p{color:#a8bfd3}header{letter-spacing:2px;font-size:13px}h1{font-size:clamp(30px,5vw,50px);margin:16px 0 4px}section{display:flex;gap:12px;flex-wrap:wrap;margin:26px 0}section div{flex:1;min-width:175px;background:#132c40;padding:18px;border-radius:12px;color:#cce0f0}strong{display:block;font-size:33px;color:#65e7c7}section div:nth-child(2) strong{color:#ffbc74}button{border:1px solid #49657a;border-radius:24px;background:none;color:white;padding:9px 15px;margin:0 5px 5px 0;cursor:pointer}button[aria-pressed=true]{background:#73e5ca;color:#082333}article{overflow:auto}table{width:100%;border-collapse:collapse;text-align:left;white-space:nowrap}td,th{font:15px monospace;padding:12px;border-bottom:1px solid #284257}th{color:#a1bfda}td:nth-child(2){color:#72e4ca}tr:hover{background:#143249}output{display:block;margin:14px 0;color:#7ee7d1}</style>
<header>APEXPLANET &nbsp; / &nbsp; TASK 02 &nbsp; / &nbsp; SUMIT SAINI</header>
<h1>Loopback traffic review</h1><p>HTTP access decisions · Application messages recorded on Debian</p>
<section>METRICS</section><p>The restricted service denied metrics access and kept the health check available.</p>
<nav><button aria-pressed=true>All</button><button>HTTP</button><button>FTP</button><button>DNS</button></nav>
<output aria-live=polite>TOTAL</output><article><table><thead><tr><th>#</th><th>Protocol</th><th>Sender</th><th>Message</th><th>Bytes</th></tr></thead><tbody>ROWS</tbody></table></article>
<p>Application bytes only. No raw network headers or scanner findings. The FTP exchange used no credentials.</p>
<script>
const buttons=document.querySelectorAll('button');
for(const b of buttons)b.onclick=()=>{
 let count=0,bytes=0;
 for(const x of buttons)x.setAttribute('aria-pressed',String(b===x));
 for(const row of document.querySelectorAll('tbody tr')){
 row.hidden=b.textContent!=='All' && row.dataset.proto!==b.textContent;
 if(!row.hidden){count++;bytes+=Number(row.dataset.size)}
 }
 document.querySelector('output').textContent=count+' messages / '+bytes+' bytes';
};
</script></html>"""
(ROOT/'Dashboard.html').write_text(page.replace('METRICS',metrics).replace('TOTAL',f"{len(events)} messages / {sum(e['size'] for e in events)} bytes").replace('ROWS',''.join(rows)))
print('Dashboard.html | verified evidence | HTTP, FTP and DNS filters')
