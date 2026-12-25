"""カフェBGMを作曲してMIDIにする。songs.json に曲目も書き出す"""
import random,json,mido
from mido import Message as Msg,MidiFile,MidiTrack,MetaMessage as Meta,bpm2tempo
PC=dict(C=0,Db=1,D=2,Eb=3,E=4,F=5,Gb=6,G=7,Ab=8,A=9,Bb=10,B=11)
# 種類: (3度,5度,7度,9度など), メロディの音階
QS={'M7':([4,7,11,14],[0,2,4,6,7,9,11]),'6':([4,7,9,14],[0,2,4,7,9]),'m7':([3,7,10,14],[0,2,3,5,7,9,10]),'m6':([3,7,9,14],[0,2,3,5,7,9]),
'7':([4,9,10,14],[0,2,4,7,9,10]),'7b':([4,8,10,13],[0,1,4,7,8,10]),'h':([3,6,10,12],[0,3,5,6,8,10]),'o':([3,6,9,12],[0,2,3,5,6,8,9]),'':([4,7,12,14],[0,2,4,7,9]),'m':([3,7,12,14],[0,2,3,5,7])}
def ch(s):
    r=s[:2] if len(s)>1 and s[1]=='b' and s[:2] in PC else s[0]
    return PC[r],s[len(r):]
def P(s): return [[ch(x) for x in b.split(',')] for b in s.split()]
MAJ=[(P('CM7 CM7 D7 D7 Dm7 G7 CM7 Dm7,G7'),P('FM7 Fm6 Em7 A7b Dm7 D7 Dm7 G7')),
(P('CM7 Am7 Dm7 G7 Em7 A7b Dm7 G7'),P('Gm7 C7 FM7 FM7 Am7 D7 Dm7 G7')),
(P('C6 Dbo Dm7 G7 Em7 Ebo Dm7 G7'),P('FM7 Bb7 CM7 A7b D7 D7 Dm7 G7')),
(P('FM7 Bb7 CM7 CM7 Dm7 G7 Em7 A7b'),P('AbM7 AbM7 CM7 CM7 AbM7 Ab6 Dm7 G7')),
(P('CM7 Bh,E7b Am7 Gm7,C7 FM7 Fm6 Em7,A7b Dm7,G7'),P('EM7 EM7 Gbm7 B7 CM7 A7b Dm7 G7')),
(P('Dm7 G7 CM7 CM7 Fm6 Bb7 EbM7 G7'),P('EbM7 Cm7 Fm7 Bb7 CM7 A7b Dm7 G7')),
(P('CM7 EbM7 AbM7 Dm7,G7 CM7 Gm7,C7 FM7 G7'),P('Am7 Em7 FM7 CM7 Am7 D7 Dm7 G7'))]
MIN=[(P('Am7 Am7 Bh E7b Am6 Am6 Bh E7b'),P('Dm7 G7 CM7 FM7 Bh E7b Am7 E7b')),
(P('Am7 Dm7 G7 CM7 FM7 Bh E7b Am6'),P('Gm7 C7 FM7 FM7 Bh E7b Am7 E7b')),
(P('Am7 AbM7 Gm7 Gbh FM7 E7b Am6 E7b'),P('Dm7 Dm7 Am7 Am7 B7 B7 Bh E7b')),
(P('Dm7 Dm7 Am7 Am7 Bh E7b Am7 A7b'),P('FM7 G7 Em7 Am7 Dm7 G7 CM7 E7b'))]
FOLK=[(P('C FM7 C G Am7 FM7 C G'),P('Am7 Em7 FM7 C Am7 Em7 FM7 G')),(P('C Em7 FM7 C FM7 Em7 Dm7 G'),P('FM7 G Em7 Am7 FM7 C Dm7 G')),(P('FM7 C Dm7 Am7 FM7 C G G'),P('Am7 G FM7 FM7 Am7 G Dm7 G'))]
SOUL=[(P('Dm7 Em7 FM7 Em7 Dm7 Em7 FM7 G7'),P('Am7 D7 Am7 D7 FM7 Em7 Dm7 G7')),(P('CM7 CM7 Fm6 Fm6 CM7 CM7 AbM7 Bb7'),P('FM7 Em7 Dm7 CM7 FM7 Em7 AbM7 G7')),(P('Am7 D7 Am7 D7 Am7 D7 FM7 E7b'),P('FM7 G7 Em7 Am7 FM7 G7 AbM7 G7'))]
# メロディのリズム（4拍子2小節 / 3拍子2小節 / フォーク）: 拍の位置
RB=[[.5,1.5,3,4,5.5],[0,1.5,3,4.5],[1,1.5,2.5,3.5,5],[0,2.5,3,3.5,5.5],[1.5,2,3.5,4.5,6],[0,1,1.5,3.5],[2,2.5,3,3.5,4.5,6],[.5,1,1.5,3.5,5.5]]
RS=[[0,1,1.5,3,4.5],[1.5,2,3,3.5,5],[0,.5,1,2.5,3.5,5],[2,3,3.5,4,5.5],[1,2.5,3.5,4.5],[0,1.5,2,2.5,4]]
RW=[[0,2,3,5],[0,1,2,3],[0,1.5,2,3,4],[1,2,3,5],[0,2.5,3],[0,3,4,5]]
RF=[[0,1,1.5,2,4],[0,.5,1,2.5,4,5],[1,1.5,2,3,4],[0,2,3,4,6]]
RL=[[0,3,4],[1,2,3,4.5],[0,1.5,2,5],[2,3,4,6]]
# 楽器: 番号, 音域, 音量, 息の楽器か
I=dict(sax=(66,(50,69),82,1),alto=(65,(55,71),74,1),flute=(73,(62,76),70,1),clar=(71,(53,71),88,1),vib=(11,(55,74),84,0),piano=(0,(57,75),84,0),
jgtr=(26,(52,71),98,0),nyl=(24,(52,71),104,0),steel=(25,(52,71),110,0),ep=(4,(53,71),80,0),acc=(21,(55,72),92,1),harm=(22,(57,72),92,1),trp=(59,(55,71),82,1),cello=(42,(45,64),68,1))
NM=dict(sax='サックス',alto='アルトサックス',flute='フルート',clar='クラリネット',vib='ビブラフォン',piano='ピアノ',jgtr='ジャズギター',nyl='ガットギター',steel='アコギ',ep='エレピ',acc='アコーディオン',harm='ハーモニカ',trp='トランペット',cello='チェロ')
class Song:
    def __init__(s,seed,style,bpm,lead,solo,comp,key,minor,form,meter=4,swing=0):
        s.R=random.Random(seed);s.style,s.bpm,s.lead,s.solo,s.comp,s.meter,s.swing=style,bpm,lead,solo,comp,meter,swing
        bank=FOLK if style=='folk' else SOUL if style=='soul' else MIN if minor else MAJ
        a,b=s.R.choice(bank);tr=lambda sec:[[((r+key)%12,q) for r,q in bar] for bar in sec]
        s.A,s.B=tr(a),tr(b);s.home=((key+(9 if minor else 0))%12,'m6' if minor else '6')
        s.secs=form;s.ev={};s.t=0;s.pv={};s.build()
    def add(s,c,beat,n,v,d,hum=.012):
        R=s.R
        if s.swing and abs(beat%1-.5)<.01: beat+=s.swing
        t=max(0,beat+R.gauss(0,hum)*s.bpm/60*.7);v=int(max(8,min(118,v+R.gauss(0,3.5))));s.ev.setdefault(c,[]).append((t,n,v,max(.05,d)))
    def voic(s,c,q,lo=50,hi=67,k=3):
        ts={'m7':[3,7,10,12],'7':[4,7,10,14],'m6':[3,7,9,12]}.get(q[1],QS[q[1]][0]);ts=[ts[0],ts[2],ts[3],ts[1]][:k];pv=s.pv.get(c,[(lo+hi)//2+i*4-4 for i in range(k)]);best=None
        for inv in range(k):
            o=ts[inv:]+ts[:inv];n=[];last=lo-1
            for t in o:
                x=(q[0]+t)%12
                while x<=last:x+=12
                if last==lo-1:
                    while x<lo:x+=12
                n.append(x);last=x
            for sh in(0,12):
                m=[x+sh for x in n]
                if m[-1]>hi+2:continue
                cost=sum(abs(x-y) for x,y in zip(m,pv))+(6 if any(y-x==1 for x,y in zip(m,m[1:])) else 0)
                if best is None or cost<best[0]:best=(cost,m)
        r=best[1] if best else sorted(53+(q[0]+t-53)%12 for t in ts);s.pv[c]=r;return r
    def at(s,bar,x): return bar[min(len(bar)-1,int(x/(s.meter/len(bar))))]
    def bn(s,pc,lo=28):
        n=pc+24
        while n<lo:n+=12
        return n
    # ---- 伴奏 ----
    def comping(s,t,bar,i,lv,c=1):
        R,M,st=s.R,s.meter,s.style;ins=s.comp;g=I[ins][2]*lv*(.95 if ins=='jgtr' else .8 if ins=='piano' else .72)
        def hit(x,d,v=1,k=3):
            q=s.at(bar,min(x+.5,M-.01)) if x>=M-.5 and 0 else s.at(bar,x);ns=s.voic(c,q,50,67,k);strum=.022 if ins in('nyl','steel','jgtr') else .004
            for j,n in enumerate(ns): s.add(c,t+x+j*strum*s.bpm/60,n,g*v*(1 if j==len(ns)-1 else .88),d,.006)
        if st in('bossa','slowbossa','samba'):
            pats=[[(0,.9),(1.5,.9),(3,.8)],[(1,.9),(2.5,.9)],[(0,.4),(1,.4),(2.5,.9),(3.5,.4)],[(.5,.9),(2,.4),(3,.8)],[(0,1.3),(1.5,1.9)]]
            if i%8==0:s.cp=R.sample(range(5),2)
            for x,d in pats[s.cp[i%2]]:
                if x==0 or R.random()<.93:hit(x,d*(.8 if st=='samba' else 1.05),1 if x%1==0 else .9)
        elif st=='ballad':
            hit(0,M*.95,.85,4)
            if R.random()<.6:hit(2.5 if R.random()<.5 else 2,1.4,.6)
        elif st=='swing':
            for x,d in R.choice([[(0,1.2),(1.5,.3)],[(1.5,1)],[(.5,.3),(2.5,1)],[(1,.3),(2.5,.4)],[(0,3)],[(1.5,.3),(3.5,.4)]]):hit(x,d,.9)
        elif st=='waltz':
            for x,d in R.choice([[(1,.5),(2,.5)],[(1,1.6)],[(0,1.3),(1.5,1.2)],[(1,.5),(2.5,.4)]]):hit(x,d,.85)
        elif st=='musette':hit(1,.5,.85);hit(2,.45,.75)
        elif st=='bolero':
            ns=s.voic(c,s.at(bar,0),50,67,4)
            for k,x in enumerate([0,.5,1,1.5,2,2.5,3,3.5]):
                q=s.at(bar,x);ns=s.voic(c,q,50,67,4);s.add(c,t+x,ns[[0,1,2,3,2,1,2,1][k]],g*(.95 if x%2==0 else .75),1.1)
        elif st=='folk':
            q=s.at(bar,0);r=s.bn(q[0],43);ns=s.voic(c,q,52,67,3)
            for k,(x,n) in enumerate([(0,r),(.5,ns[1]),(1,ns[2]),(1.5,ns[0]),(2,r+(7 if r<48 else -5)),(2.5,ns[1]),(3,ns[2]),(3.5,ns[1])]):
                if R.random()<.95:s.add(c,t+x,n,g*(1.05 if x%2==0 else .78),1.5)
        elif st=='soul':
            for x,d,v in ([(0,1.4,1),(2.5,.4,.8),(3.5,.4,.8)] if i%2==0 else [(0,.5,.95),(1.5,1.5,.85),(3.5,.3,.7)]):hit(x,d,v)
    def bass(s,t,bar,nx,i,lv):
        R,M,st=s.R,s.meter,s.style;c=2;v=88*lv;q=s.at(bar,0);r=s.bn(q[0]);q2=s.at(bar,M/2);r2=s.bn(q2[0]);f5=6 if q2[1] in('h','o') else 7;f=r2+f5 if r2+f5<45 else r2+f5-12
        if len(bar)>1:f=r2
        n0=s.bn(nx[0][0])
        if st in('bossa','slowbossa','bolero'):
            s.add(c,t,r,v,1.35);s.add(c,t+2,f,v*.92,1.35)
            if st!='bolero':
                if R.random()<.8:s.add(c,t+1.5,f if len(bar)<2 else r,v*.62,.4)
                if R.random()<.8:s.add(c,t+3.5,n0,v*.66,.4)
        elif st=='samba':
            for x,n,k in((0,r,.7),(.5,r,.5),(2,f,1),(3.5,n0,.6)):s.add(c,t+x,n,v*k,.7 if k==1 else .4)
        elif st=='swing':
            tn=QS[q[1]][0];cand=[r+tn[0],r+(tn[1] if tn[1]<9 else 7),r+(tn[1] if tn[1]<9 else 7)-12]
            line=[r,R.choice(cand),f if len(bar)==1 else r2,n0+R.choice([-1,1,2,-2])];line=[n if 27<n<50 else n-12 if n>=50 else n+12 for n in line]
            for k,n in enumerate(line):s.add(c,t+k,n,v*(.95 if k%2 else .88),.92)
            if R.random()<.12:s.add(c,t+2.5,line[2],v*.5,.3)
        elif st in('waltz','musette'):
            s.add(c,t,r,v,1.8 if st=='waltz' else .9)
            if st=='waltz' and R.random()<.5:s.add(c,t+2,R.choice([f,n0+R.choice([-1,2])]),v*.75,.8)
        elif st=='ballad':
            s.add(c,t,r,v*.95,2.4 if R.random()<.6 else 1.7)
            if R.random()<.6:s.add(c,t+R.choice([2,2.5,3]),R.choice([f,n0-1]),v*.7,.9)
        elif st=='folk':s.add(c,t,r,v*.85,1.8);s.add(c,t+2,f,v*.75,1.8)
        elif st=='soul':
            for x,n,k,d in((0,r,1,.9),(1.5,r,.65,.4),(2.5,f,.8,.6),(3.5,n0-1 if R.random()<.4 else r,.6,.35)):
                if x in(0,2.5) or R.random()<.8:s.add(c,t+x,n,v*k,d)
    def drums(s,t,i,lv,fill):
        R,st,M=s.R,s.style,s.meter;D=lambda x,n,v,h=.006:s.add(9,t+x,n,v*lv*dict(swing=1.9,waltz=1.7,ballad=1.3,bolero=1.2).get(st,1),.2,h)
        if st in('bossa','slowbossa'):
            for x in(0,1.5,2,3.5):D(x,36,48 if x%2==0 else 32)
            cl=[(0,1.5,3),(1,2.5)] if s.var%2 else [(1,2),(0,1.5,3)]
            if st=='bossa' or s.var%3:
                for x in cl[i%2]:D(x,37,46 if R.random()<.9 else 25)
            for k in range(8):D(k/2,[70,82,42][s.var%3],[40,24,31,26][k%4])
        elif st=='samba':
            for x in(0,1.5,2,3.5):D(x,36,40 if x!=2 else 54)
            for k in range(8):D(k/2,42,[34,22,42,24][k%4])
            for x in((0,1,2.5,3.5),(.5,1.5,2,3.5))[i%2]:D(x,37,44)
        elif st=='swing':
            for x in(0,1,1.5,2,3,3.5):D(x,51 if s.var%2 else 40,[30,42,24][0 if x%2==0 else 1 if x%1==0 else 2])
            for x in(1,3):D(x,44,38)
            if R.random()<.3:D(R.choice([1.5,2.5,3.5]),38,30)
        elif st=='waltz':
            for x in(0,1,2)+((1.5,) if R.random()<.5 else()):D(x,51 if s.var%2 else 40,34 if x==0 else 27)
            D(0,36,34);D(1,44,32)
            if R.random()<.3:D(2.5,38,26)
        elif st=='ballad':
            D(0,40,34);D(2,40,34);D(1,44,28);D(3,44,28);D(0,36,28)
        elif st=='bolero':
            for x,n,v in((0,36,38),(0,62,40),(1,63,42),(1.5,63,30),(2,62,38),(3,64,48),(3.5,64,42)):D(x,n,v)
            for x in(0,.5,.75,1,1.5,2,2.5,3,3.5):D(x,70,30 if x%1==0 else 20)
        elif st=='folk':
            for x in range(4):D(x,82,24 if x%2 else 16);D(x+.5,82,15)
            D(0,36,40);D(2.5,36,30);D(2,37,30)
        elif st=='soul':
            for x in(0,2.5)+((1.5,) if i%2 else()):D(x,36,56)
            for x in(1,3):D(x,37,54)
            for k in range(8):D(k/2,42,[36,22][k%2])
        if fill and M==4:
            for x,n in R.choice([[(3,38),(3.5,38)],[(2.5,38),(3,38),(3.5,45)],[(3.5,38)]]):D(x,n,38)
    # ---- 旋律 ----
    def near(s,p,pcs,lo,hi,no=None):
        o=[n for n in range(lo,hi+1) if n%12 in pcs and n!=no];return min(o,key=lambda n:(abs(n-p),s.R.random()))
    def phrase(s,sec,rng,dense=0):
        R,M=s.R,s.meter;bank=RW if M==3 else RL if s.style in('ballad',) else RF if s.style=='folk' else RS if s.style in('swing','soul') else RB
        lo,hi=rng;r1,r2,r3=(R.sample(bank,3));sh1=[R.choice([-2,-1,1,2,3,-3,1,-1]) for _ in range(8)];sh2=[R.choice([-2,-1,1,2]) for _ in range(8)]
        plan=R.choice([[(r1,sh1),(r1,sh1),(r2,sh2),0],[(r1,sh1),(r2,sh2),(r1,sh1),0],[(r1,sh1),(r2,sh2),(r3,sh1),0],[(r1,sh1),0,(r1,sh1),0]])
        out=[];p=(lo+hi)//2+R.randint(-3,3);peak=R.choice([1,2])
        for h,pl in enumerate(plan):
            if pl==0:rh,sh=R.choice([[0],[0,1.5],[.5,1.5]] if M==4 else [[0],[0,2]]),sh2
            else:rh,sh=pl
            if h==peak:p=min(hi-2,p+3)
            for k,x in enumerate(rh):
                b=h*2+int(x>=M);q=s.at(sec[b],x-(M if x>=M else 0));ct,sc=QS[q[1]];cts={(q[0]+z)%12 for z in ct};scs={(q[0]+z)%12 for z in sc}
                nx=rh[k+1] if k+1<len(rh) else 2*M-(.6 if pl else 0);long=nx-x>=1
                g=p+sh[k%8]*(1.7 if k%3 else 1.1);g=p-2 if g>hi else p+2 if g<lo else g
                p2=s.near(g,cts if long or k==0 else scs,lo,hi,p if R.random()<.85 else None)
                if abs(p2-p)>9:p2=s.near(p,cts,lo,hi)
                p=p2;out.append((h*2*M+x,p,min(nx-x,3.5)))
        return out
    def solo_line(s,sec,rng):
        R,M=s.R,s.meter;lo,hi=rng;out=[];p=(lo+hi)//2;d=R.choice([-1,1]);bar=0;slow=s.style=='ballad'
        while bar<8:
            n=R.choice([1,2,2]);x=R.choice([.5,1,0,1.5]);end=min(8-bar,n)*M-R.choice([1,1.5,2])
            while x<end:
                b=bar+int(x//M);q=s.at(sec[min(7,b)],x%M);ct,sc=QS[q[1]];cts={(q[0]+z)%12 for z in ct};scs={(q[0]+z)%12 for z in sc}
                st=R.choice([.5,.5,.5,1,1.5] if not slow else [.5,1,1,1.5]);on=x%1==0
                if R.random()<.22 or p>=hi-2 or p<=lo+2:d=-1 if p>(lo+hi)/2 else 1
                p=max(lo,min(hi,s.near(max(lo,min(hi,p+d*(R.choice([3,4,5]) if R.random()<.2 else 1.7))),cts if on else scs,lo,hi,p)))
                out.append((bar*M+x,p,st));x+=st
            if out:out[-1]=(out[-1][0],out[-1][1],min(1.6,out[-1][2]+.8))
            bar+=n
        return out
    def play(s,ph,t,ins,lv,c,orn=.1):
        R=s.R;_,_,g,wind=I[ins];top=max(n for _,n,_ in ph);bot=min(n for _,n,_ in ph)
        for x,n,d in ph:
            v=g*lv*(.86+.16*(n-bot)/(top-bot+1))*(1.05 if x%1 else 1);lay=R.uniform(0,.05)
            if s.style!='samba' and d>=1 and R.random()<orn:s.add(c,t+x-.12,n-R.choice([1,2]),v*.6,.12)
            s.add(c,t+x+lay,n,v,d*(.97 if wind else .92));
            if wind and d>=1.2:s.cc.append((c,t+x+lay,d))
    def build(s):
        M=s.meter;s.cc=[];s.var=s.R.randrange(6);rl=I[s.lead][1];rs=I[s.solo][1];mA,mB=s.phrase(s.A,rl),s.phrase(s.B,rl);seq=[]
        for sec in s.secs:seq.append((sec,s.A if sec in'IAaXO' else s.B))
        flat=[]
        for sec,bars in seq:flat+=[(sec,b,k) for k,b in enumerate(bars[4:] if sec=='I' else bars)]
        t=0
        for i,(sec,bar,k) in enumerate(flat):
            nx=flat[i+1][1] if i+1<len(flat) else [s.home];n=4 if sec=='I' else 8;lv=dict(I=.86,A=.95,B=1.0,a=.9,b=.95,X=1.04,Y=1.06,Q=.8).get(sec,1)
            quiet=sec=='Q';drum=s.style!='solo' and not quiet and not(sec=='I' and s.R.random()<0)
            s.comping(t,bar,i,lv)
            if not(sec=='I' and s.var%2):s.bass(t,bar,nx,i,lv)
            if drum and s.useD and not(sec=='I' and s.var%3==0):s.drums(t,i,lv,k==n-1 and s.R.random()<.6)
            if k==0:
                if sec in'Aa':s.play(mA,t,s.lead,lv,0,.1 if sec=='A' else .3)
                elif sec in'BbQ':s.play(mB,t,s.lead,lv,0,.2)
                elif sec in'XY':s.play(s.solo_line(bars_of(seq,sec,s),rs),t,s.solo,lv*.96,3,.1)
            t+=M
        # おしまい: ゆっくり止まる和音
        s.end=t;r=s.bn(s.home[0]);s.add(2,t,r,80,5)
        for j,n in enumerate(s.voic(1,s.home,50,69,4)):s.add(1,t+j*.09,n,I[s.comp][2]*.62,5)
        s.play([(0,s.near(sum(rl)//2,{(s.home[0]+7)%12,(s.home[0]+14)%12},*rl),4)],t,s.lead,.8,0,0)
        if s.useD:s.add(9,t,36,30,.2)
        s.t=t+6
    useD=True
    def save(s,path):
        T=480;mf=MidiFile(ticks_per_beat=T);tr=MidiTrack();mf.tracks.append(tr);e=[(0,0,Meta('set_tempo',tempo=bpm2tempo(s.bpm)))]
        for k in range(6):e.append((int((s.end-4+k*.8)*T),0,Meta('set_tempo',tempo=bpm2tempo(s.bpm*(1-.055*(k+1))))))
        bassp=35 if s.style in('soul',) else 32
        for c,(p,pan,rev) in {0:(I[s.lead][0],70,62),1:(I[s.comp][0],44,46),2:(bassp,64,18),3:(I[s.solo][0],80,60),9:(40,60,34)}.items():
            e+=[(0,0,Msg('program_change',channel=c,program=p)),(0,1,Msg('control_change',channel=c,control=10,value=pan)),(0,1,Msg('control_change',channel=c,control=91,value=rev)),(0,1,Msg('control_change',channel=c,control=7,value={0:98,1:80,2:82,3:96,9:74}[c]))]
        for c,t,d in s.cc:
            for k in range(7):
                f=k/6;e.append((int((t+d*f)*T),1,Msg('control_change',channel=c,control=11,value=int(92+26*min(1,f*2.2)-22*max(0,f-.6)))));e.append((int((t+d*f)*T),1,Msg('control_change',channel=c,control=1,value=int(38*max(0,f-.3)))))
        for c,l in s.ev.items():
            busy={}
            for t,n,v,d in sorted(l):
                a,b=int(t*T),int((t+d)*T)
                if n in busy and busy[n][0]>a:busy[n][1][0]=a-1
                o=[b];busy[n]=(b,o);e.append((a,3,Msg('note_on',channel=c,note=n,velocity=v)));e.append((o,2,Msg('note_off',channel=c,note=n)))
        e=sorted(((x[0][0] if isinstance(x[0],list) else x[0],x[1],x[2]) for x in e),key=lambda x:(x[0],x[1]));last=0
        for a,_,m in e:tr.append(m.copy(time=max(0,a-last)));last=max(last,a)
        mf.save(path)
def bars_of(seq,sec,s):return s.A if sec=='X' else s.B
F1='IAABaXXYaBa';F2='IABaXYaQa';F3='IAaBXaQa';F4='IABXBaXBa';F5='IAABaXBa';F6='IABaXYXBaYa'
# (曜日ごと12曲) 名前, 型, 速さ, 主役, ソロ, 伴奏, 調, 短調, 構成, 拍子, はね
K='bossa slowbossa samba swing waltz ballad bolero folk soul musette'.split()
L=dict(bossa='ボサノバ',slowbossa='ゆったりボサノバ',samba='軽快なサンバ',swing='ジャズ',waltz='ジャズワルツ',ballad='しっとりバラード',bolero='ラテン',folk='アコースティック',soul='ソウル風',musette='パリのカフェ風')
DAYS=[
[('bossa',126,'nyl','piano','nyl',2,0,F2),('swing',112,'piano','jgtr','jgtr',5,0,F2),('folk',92,'steel','harm','steel',0,0,F2),('slowbossa',98,'sax','ep','nyl',10,0,F5),('waltz',138,'piano','vib','jgtr',7,0,F6),('samba',178,'flute','piano','nyl',3,0,F6),('soul',84,'ep','sax','ep',0,0,F2),('bossa',134,'vib','jgtr','nyl',8,1,F1),('ballad',66,'piano','cello','piano',5,0,'IABaXBa'),('musette',156,'acc','clar','nyl',10,1,F6),('bolero',104,'trp','piano','nyl',5,1,F2),('bossa',120,'piano','flute','nyl',0,0,F2)],
[('slowbossa',104,'flute','nyl','nyl',9,1,F5),('soul',90,'jgtr','ep','ep',7,0,F2),('swing',128,'vib','piano','piano',3,0,F2),('bossa',130,'sax','piano','nyl',5,0,F1),('folk',100,'nyl','cello','steel',2,0,F2),('waltz',126,'jgtr','piano','piano',0,1,F4),('ballad',62,'sax','piano','piano',10,0,'IABaXBa'),('samba',186,'piano','jgtr','nyl',2,0,F6),('bolero',98,'nyl','flute','nyl',7,1,F2),('bossa',138,'trp','vib','nyl',10,0,F1),('musette',148,'clar','acc','nyl',2,0,F6),('swing',104,'alto','piano','jgtr',8,0,F5)],
[('waltz',132,'flute','piano','jgtr',5,0,F6),('bossa',122,'ep','sax','nyl',7,0,F2),('folk',86,'harm','steel','steel',9,0,F5),('swing',136,'jgtr','vib','piano',10,0,F1),('slowbossa',96,'cello','nyl','nyl',2,1,F5),('soul',94,'sax','jgtr','ep',5,0,F2),('samba',174,'nyl','flute','nyl',0,1,F6),('ballad',70,'jgtr','piano','piano',3,0,'IABaXBa'),('bossa',132,'clar','piano','nyl',10,0,F1),('bolero',108,'vib','trp','nyl',2,1,F2),('swing',118,'piano','piano','jgtr',7,1,F2),('musette',160,'acc','nyl','nyl',5,0,F6)],
[('bossa',128,'flute','vib','nyl',5,1,F1),('ballad',64,'cello','piano','piano',7,0,'IABaXBa'),('soul',80,'vib','ep','ep',2,0,F5),('waltz',144,'sax','jgtr','piano',10,0,F6),('swing',122,'clar','piano','jgtr',0,0,F2),('slowbossa',102,'nyl','piano','nyl',7,0,F5),('folk',104,'piano','steel','steel',5,0,F2),('samba',182,'jgtr','flute','nyl',8,0,F6),('bossa',136,'acc','piano','nyl',2,1,F1),('swing',140,'trp','jgtr','piano',3,0,F1),('bolero',100,'piano','nyl','nyl',10,1,F2),('waltz',120,'vib','ep','nyl',2,1,F4)],
[('samba',184,'sax','piano','nyl',7,0,F6),('bossa',124,'jgtr','ep','nyl',3,0,F2),('musette',152,'acc','piano','nyl',9,1,F6),('soul',96,'flute','ep','ep',10,0,F2),('swing',132,'sax','piano','piano',5,0,F1),('folk',96,'steel','flute','steel',7,0,F2),('bossa',140,'piano','trp','nyl',5,0,F1),('waltz',136,'clar','vib','jgtr',3,0,F6),('slowbossa',100,'vib','cello','nyl',0,0,F5),('bolero',110,'sax','piano','nyl',2,1,F2),('ballad',68,'trp','ep','piano',8,0,'IABaXBa'),('bossa',130,'nyl','nyl','nyl',9,0,F2)]]
if __name__=='__main__':
    js=[]
    for d,day in enumerate(DAYS):
        for n,(st,bpm,ld,so,cp,key,mi,form) in enumerate(day):
            Song.useD=not(st=='folk' and n%2==0 or st=='musette' and d%2)
            s=Song(5000+d*100+n,st,bpm,ld,so,cp,key,mi,form,3 if st in('waltz','musette') else 4,.15 if st in('swing','waltz') else .06 if st=='soul' else 0)
            f='%d-%02d'%(d+1,n+1);s.save(f'out/{f}.mid');js.append(dict(f=f,style=L[st],lead=NM[ld],sec=round(s.t*60/bpm)))
    json.dump(js,open('songs.json','w'),ensure_ascii=False);print(len(js),'曲',sum(x['sec'] for x in js)//60,'分',sorted(x['sec'] for x in js))
