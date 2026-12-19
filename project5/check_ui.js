const fs=require('node:fs'),assert=require('node:assert/strict');
class E{
 constructor(){this.children=[]}
 set textContent(v){this.children=[];this.text=v}
 get textContent(){return this.text}
 appendChild(c){this.children.push(c)}
 setAttribute(k,v){this[k]=v}
}
const el={},panels=[new E(),new E(),new E()];
const document={getElementById:k=>el[k]??=new E(),createElement:()=>new E(),querySelectorAll:()=>panels};
document.getElementById('tabs').children=[new E(),new E(),new E()];
const source=fs.readFileSync('Signal_Desk.html','utf8').split('<script>')[1].split('</script>')[0];
eval(source);
for(const n of [0,2,1,2,0,2,0,1]){el.choices.children[n].onclick();el.next.onclick()}
assert.match(el.score.text,/8 CORRECT/);
el.reset.onclick();assert.match(el.score.text,/0 CORRECT/);
el.tabs.children[1].onclick();assert.equal(panels[1].hidden,false);
for(const [i,n] of [4,3,2,0].entries()){el.thresholds.children[i].onclick();assert.equal(el.matches.children.filter(r=>r.className==='accent').length,n)}
el.tabs.children[2].onclick();assert.equal(el.log.children.length,11);
for(let i=0;i<5;i++)el.advance.onclick();
assert.equal(el.current.text,'Incident closed');
assert.equal(el.log.children.length,13);
assert.equal(el.mail.children.filter(r=>r.children[2].text==='Removed').length,3);
el.advance.onclick();assert.equal(el.current.text,'Ready for review');
console.log('PASS | inbox, scores, reset, four thresholds, five phases, recovery log and restart')
