// Lightweight DOM harness checks state transitions, not browser layout.
const fs=require('node:fs'), assert=require('node:assert/strict');
class Element{
 constructor(){this.children=[];this.style={}}
 appendChild(e){this.children.push(e)}
 replaceChildren(){this.children=[]}
 setAttribute(k,v){this[k]=v}
}
const els={},buttons=[new Element(),new Element(),new Element()],sections=buttons.map(()=>new Element());
const document={getElementById:k=>els[k]??=new Element(),createElement:()=>new Element(),
 querySelectorAll:s=>s==='nav button'?buttons:sections};
document.getElementById('count').value=5;
document.getElementById('seconds').value=60;
const js=fs.readFileSync('Security_Console.html','utf8').split('<script>')[1].split('</script>')[0];
eval(js);
assert.equal(els.cards.children.length,4);
buttons[1].onclick();
assert.equal(sections[1].hidden,false);
assert.match(els.total.textContent,/^3 of/);
els.seconds.value=55;
els.seconds.oninput();
assert.match(els.total.textContent,/^2 of/);
els.reset.onclick();
assert.match(els.total.textContent,/^3 of/);
console.log('PASS | 60 seconds: 3 reviews | 55 seconds: 2 reviews | reset: 3');
buttons[2].onclick();
for(const answer of [1,0,1,0]){
 els.answers.children[answer].onclick();
 els.answers.children[answer].onclick();
 assert.match(els.feedback.textContent,/Correct/);
 if(els.progress.value===4)assert.match(els.feedback.textContent,/4 \/ 4/);
 els.next.onclick();
}
assert.equal(els.progress.value,0);
els.answers.children[0].onclick();
assert.match(els.feedback.textContent,/Review/);
console.log('PASS | four training cases, scoring, feedback and restart');
