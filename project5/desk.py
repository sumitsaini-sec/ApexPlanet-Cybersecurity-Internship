"""Optional PyQt5 desktop client. The same exercise is also available in HTML."""
from PyQt5.QtWidgets import (QApplication,QWidget,QVBoxLayout,QHBoxLayout,QLabel,
                            QPushButton,QFrame,QGridLayout)
from PyQt5.QtCore import Qt
from engine import Exercise, CASES, STEPS, OFFSETS
import sys

STYLE="""
QWidget {background:#0b1726;color:#ecf3ff;font:16px 'DejaVu Sans'}
QFrame#card {background:#13263a;border:1px solid #294259;border-radius:14px}
QLabel {background:transparent;border:none}
QLabel#title {font:bold 30px 'DejaVu Sans'}
QLabel#big {font:bold 26px 'DejaVu Sans'}
QLabel#small {font:bold 13px 'DejaVu Sans';color:#89a8c3}
QLabel#mint {color:#73e5c0;font:bold 16px 'DejaVu Sans'}
QLabel#amber {color:#ffc77d;font:bold 16px 'DejaVu Sans'}
QLabel#soft {color:#bed0e2;font:16px 'DejaVu Sans'}
QPushButton {background:#182f47;border:1px solid #35526c;border-radius:8px;text-align:left;padding:10px 13px}
QPushButton:hover {border:1px solid #7bedd1}
QPushButton#on {background:#79e6c2;color:#082034;font-weight:bold}
QPushButton#chosen {background:#24425c;border-color:#75e8cc;color:#99ffdd}
QPushButton#off {color:#98afc4}
"""
def label(s,kind=''):
    x=QLabel(s)
    x.setTextFormat(Qt.PlainText)
    x.setWordWrap(kind not in ('title','small','amber','mint') or len(s)>40)
    x.setObjectName(kind)
    return x

def button(s,fn,kind=''):
    b=QPushButton(s)
    b.setObjectName(kind)
    b.clicked.connect(lambda _:fn())
    return b

def card(layout,stretch=0):
    f=QFrame()
    f.setObjectName('card')
    box=QVBoxLayout(f)
    box.setContentsMargins(22,18,22,18)
    box.setSpacing(11)
    layout.addWidget(f,stretch)
    return box

def line(layout):
    row=QHBoxLayout()
    row.setSpacing(12)
    layout.addLayout(row)
    return row

def textrow(layout,texts,weights,kinds):
    row=line(layout)
    for s,w,k in zip(texts,weights,kinds):
        row.addWidget(label(s,k),w)

class Desk(QWidget):
    def __init__(self):
        super().__init__()
        self.setStyleSheet(STYLE)
        self.setWindowTitle('Signal Desk | Security awareness and response')
        self.setFixedSize(1280,720)
        self.root=QVBoxLayout(self)
        self.root.setContentsMargins(34,22,34,18)
        self.tab=0
        self.idx=0
        self.answers={}
        self.threshold=2
        self.lab=Exercise()
        self.current=None
        self.draw()
    def choose(self,key,value):
        setattr(self,key,value)
        self.draw()
    def answer(self,v):
        self.answers.setdefault(self.idx,v)
        self.draw()
    def step(self):
        k=len(self.lab.rows('action'))
        if k<len(STEPS):self.lab.advance(STEPS[k])
        else:
            self.lab.db.close()
            self.lab=Exercise()
        self.draw()
    def draw(self):
        if self.current:
            self.root.removeWidget(self.current)
            self.current.hide()
            self.current.deleteLater()
        w=self.current=QWidget()
        self.root.addWidget(w)
        main=QVBoxLayout(w)
        main.setContentsMargins(0,0,0,0)
        main.setSpacing(15)
        head=line(main)
        head.addWidget(label('SIGNAL DESK    /    05','mint'))
        head.addStretch()
        for i,name in enumerate(['Training inbox','Rule review','Incident response']):
            head.addWidget(button(name,lambda i=i:self.choose('tab',i),'on' if self.tab==i else ''))
        top=line(main)
        top.addWidget(label(['Triage a message','Compare detection rules','Respond to IR-005'][self.tab],'title'))
        top.addStretch()
        top.addWidget(label('SIMULATION   /   FICTIONAL DATA','amber'))
        panel=QHBoxLayout()
        panel.setSpacing(16)
        main.addLayout(panel,1)
        [self.inbox,self.rules,self.response][self.tab](panel)
        foot=line(main)
        foot.addWidget(label('APEXPLANET    /    SUMIT SAINI    /    CAPSTONE','small'))
        foot.addStretch()
        foot.addWidget(label('Local only    •    No email sent    •    No account access','small'))
        w.show()
    def inbox(self,panel):
        left=card(panel,4)
        n=len(self.answers)
        score=sum(CASES[i]['answer']==v for i,v in self.answers.items())
        left.addWidget(label(f'INBOX     {n} / 8 REVIEWED     •     {score} CORRECT','small'))
        for i,c in enumerate(CASES):
            mark='✓' if self.answers.get(i)==c['answer'] else ('×' if i in self.answers else '·')
            left.addWidget(button(mark+'  '+c['id']+'    '+c['topic'],lambda i=i:self.choose('idx',i),'chosen' if i==self.idx else ''))
        c=CASES[self.idx]
        box=card(panel,7)
        box.addWidget(label('MESSAGE   /   '+c['id']+'     •     '+c['recipient'],'small'))
        box.addWidget(label(c['topic'],'big'))
        box.addWidget(label(c['sender']+'     /     '+c['domain'],'mint'))
        box.addWidget(label(c['body']))
        box.addWidget(label('Choose a response. Use Verify for an independent check.','soft'))
        row=line(box)
        for option in ('Keep','Verify','Report'):
            btn=button(option,lambda v=option:self.answer(v),'on' if self.answers.get(self.idx)==option else '')
            btn.setEnabled(self.idx not in self.answers)
            row.addWidget(btn)
        if self.idx in self.answers:
            correct=self.answers[self.idx]==c['answer']
            box.addWidget(label(('Correct   /   ' if correct else 'Review   /   ')+c['answer'],'mint' if correct else 'amber'))
            box.addWidget(label(c['reason'],'soft'))
        else:
            box.addWidget(label('Practice answers do not change the fixed incident log.','small'))
        box.addStretch()
        box.addWidget(button('Reset training' if n==8 else 'Next message  →',
                             (lambda:self.choose('answers',{})) if n==8 else (lambda:self.choose('idx',(self.idx+1)%8))))
    def rules(self,panel):
        a=card(panel,4)
        a.addWidget(label('MINIMUM SIGNAL COUNT','small'))
        row=line(a)
        for v in range(1,5):
            row.addWidget(button('  '+str(v),lambda v=v:self.choose('threshold',v),'on' if v==self.threshold else ''))
        m=self.lab.metrics(self.threshold)
        a.addWidget(label('Selected messages','big'))
        a.addWidget(label(', '.join(m['selected']) or 'None','mint'))
        a.addWidget(label('The domain must also appear in a user report during the first 90 seconds.','soft'))
        a.addWidget(label(['M07 is urgent but confirmed by the calendar.','All three labelled notices match in this fixture.','M04 has only two signals and drops out.','No notice meets this threshold. Precision is undefined.'][self.threshold-1],'amber'))
        a.addStretch()
        a.addWidget(label('The response exercise always uses threshold 2.','small'))
        b=card(panel,7)
        textrow(b,['ID','DOMAIN','SIGNALS','SELECTED'],[1,3,1,2],['small']*4)
        for c in CASES:
            sel=c['id'] in m['selected']
            textrow(b,[c['id'],c['domain'],str(len(c['signals'])),'Yes' if sel else 'No'],[1,3,1,2],['', 'soft','','mint' if sel else 'soft'])
        b.addStretch()
        b.addWidget(label(f"True positives  {m['tp']}     False positives  {m['fp']}     Missed  {m['fn']}",'mint'))
        b.addWidget(label('Measured on 8 labelled examples only.','small'))
    def response(self,panel):
        a=card(panel,4)
        actions=self.lab.rows('action')
        k=len(actions)
        a.addWidget(label('EXERCISE CLOCK    /    SCRIPTED','small'))
        for i,phase in enumerate(STEPS):
            t=OFFSETS[i]
            a.addWidget(label(f'+{t//60:02}:{t%60:02}     {phase}'+('   ✓' if i<k else ''),'mint' if i<k else 'soft'))
        a.addStretch()
        a.addWidget(label('Practice state is held in SQLite memory.','small'))
        a.addWidget(button('Run  /  '+STEPS[k] if k<5 else 'Restart exercise',self.step,'on'))
        b=card(panel,7)
        b.addWidget(label(['Ready for review','Incident detected','Containment verified','Copies removed','Recovery verified','Incident closed'][k],'big'))
        b.addWidget(label(actions[-1]['detail'] if k else 'Eight deliveries, one preview and two user reports. Review the correlated evidence.','soft'))
        for c in self.lab.rows('message'):
            sel=c['id'] in [r['mid'] for r in self.lab.rows('affected')]
            textrow(b,[c['id'],c['domain'],c['folder']],[1,3,2],['amber' if sel else 'soft','','amber' if sel else 'soft'])
        b.addStretch()
        b.addWidget(label('Domain policy   /   '+('notice.invalid blocked' if k>=2 else 'no block in effect'),'mint'))

if __name__=='__main__':
    app=QApplication(sys.argv)
    w=Desk()
    w.show()
    sys.exit(app.exec_())
