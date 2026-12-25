"""曜日ごとに別ジャンルのカフェBGM。拍子・リズム・編成・進行・フレーズの作り方を曜日で分ける"""
import random,json,mido
from mido import Message as Msg,MidiFile,MidiTrack,MetaMessage as Meta,bpm2tempo
from compose import Song,ch,QS
SEC={'focus':['FM7 FM7 Em7 Em7 Am7 Am7 CM7 CM7','Am7 Am7 FM7 FM7 CM7 CM7 Em7 Em7','Dm7 Dm7 FM7 FM7 Am7 Am7 Em7 Em7','CM7 CM7 Am7 Am7 Dm7 Dm7 FM7 FM7'],
 # 8小節ずつ。曜日ごとに別の進行
'bossa':['CM7 CM7 Dm7 G7 Em7 A7b Dm7 G7','FM7 Fm6 Em7 A7b Dm7 G7 CM7 CM7','Am7 Am7 Dm7 G7 CM7 FM7 Bh E7b','CM7 Dbo Dm7 G7 CM7 Am7 Dm7 G7','Gm7 C7 FM7 FM7 Fm6 Bb7 Em7 A7b'],
'trio':['CM7 Am7 Dm7 G7 Em7 Am7 Dm7 G7','FM7 Bb7 CM7 A7b D7 D7 Dm7 G7','CM7 C7 FM7 Fm6 Em7 A7b Dm7 G7','Em7 A7b Dm7 G7 CM7 C7 FM7 G7','Am7 D7 Dm7 G7 Em7 A7b Dm7 G7'],
'waltz':['CM7 FM7 Em7 A7b Dm7 G7 CM7 CM7','Bh E7b Am7 Am7 D7 D7 Dm7 G7','FM7 Em7 Dm7 CM7 FM7 Em7 Dm7 G7','Am7 AbM7 CM7 A7b Dm7 G7 CM7 G7','EbM7 AbM7 Dm7 G7 CM7 A7b Dm7 G7'],
'soul':['Dm7 G7 Dm7 G7 CM7 CM7 Em7 A7b','FM7 E7b Am7 D7 FM7 E7b Am7 Am7','Am7 Dm7 G7 CM7 FM7 Em7 Dm7 E7b','FM7 Em7 FM7 Em7 AbM7 Bb7 CM7 CM7','Em7 A7b Dm7 G7 Em7 A7b Dm7 G7'],
'folk':['C FM7 C G Am FM7 C G','FM7 C G Am FM7 C G G','C Em7 FM7 C Dm7 Am FM7 G','Am FM7 C G Am FM7 G G','C G Am Em7 FM7 C FM7 G']}
# フレーズのリズム（1小節4拍 or 3拍の2小節ぶん）
RH={'focus':[[0,2.5],[1,3,5.5],[0,1.5,4]],'bossa':[[.5,1.5,3,4.5],[1,1.5,2.5,4.5,5.5],[0,1.5,3,3.5,5]],'trio':[[1,1.5,2,2.5,4],[.5,1,1.5,3,4.5],[1.5,2,2.5,3.5,5]],
'waltz':[[0,2,3,4,5],[0,1,2,3],[1,2,2.5,3,5]],'soul':[[.75,1,1.75,2.5,4],[0,.75,1.5,3,3.75],[1.5,1.75,2.5,3,4.5]],'folk':[[0,.5,1,2,3],[0,1,1.5,2.5,4],[2,2.5,3,4,5]]}
E_,P_,N_,S_,J_,V_=4,0,24,25,26,11
# 種類, 表示名, 拍子, 和音, 重ねる和音, 敷く音, (曲ごと: 速さ, 調, 主役, 始まり方, 構成)
DAY=[('bossa','ボサノバ',4,N_,E_,None,[(122,0,P_,'full','ABAC'),(130,5,J_,'bass','ABCA'),(116,10,P_,'arp','AABC'),(136,2,V_,'count','ACAB')]),
('trio','ピアノジャズ',4,P_,J_,None,[(118,5,P_,'pickup','AABA'),(104,8,P_,'comp','ABAC'),(132,3,P_,'bass','ABCB'),(112,10,P_,'melody','AABC')]),
('folk','アコースティック',4,S_,N_,None,[(108,7,N_,'comp','ABAC'),(116,2,P_,'pickup','AABC'),(100,0,S_,'arp','ABCA'),(112,9,N_,'full','ACAB')]),
('focus','集中インスト',4,E_,12,89,[(112,0,V_,'arp','ABAC'),(116,7,E_,'full','AABC'),(108,3,P_,'bass','ABCB'),(118,10,N_,'comp','ACAB')]),
('soul','ラウンジ',4,E_,28,None,[(98,0,J_,'count','AABA'),(92,5,E_,'melody','ABAC'),(106,3,J_,'full','ABCB'),(96,10,V_,'bass','AABC')])]
INTRO=dict(full=dict(w=0,b=0,d=0,f=4,s=2),bass=dict(w=4,b=0,d=2,f=8,s=8),melody=dict(w=2,b=4,d=4,f=0,s=8),count=dict(w=2,b=2,d=0,f=6,s=4),pickup=dict(w=0,b=0,d=0,f=4,s=2),comp=dict(w=0,b=2,d=4,f=4,s=8),arp=dict(w=4,b=4,d=4,f=8,s=4))
MAJ={0,2,4,5,7,9,11}
def song(d,n):
    kind,name,M,wp,sp,pad,L=DAY[d];bpm,key,lead,how,form=L[n];R=random.Random(4200+d*10+n);s=object.__new__(Song);s.R,s.meter,s.pv=R,M,{}
    pick=R.sample(SEC[kind],3);prog={c:[((r+key)%12,q) for r,q in map(ch,p.split())] for c,p in zip('ABC',pick)}
    one=''.join(form);reps=max(1,round(215/(8*M*60/bpm*len(form))));secs=[c for _ in range(reps) for c in form]+['A']
    ev={c:[] for c in(0,1,2,3,4,9)}
    swing=.17 if kind in('trio','waltz') else 0
    def add(c,t,y,v,du,h=.01):
        v*={'trio':{1:1.3,4:1.5,9:1.45,2:.93},'folk':{1:1.2,4:1.12,9:1.1},'soul':{4:1.25,9:1.25},'focus':{0:1.45 if lead==V_ else 1}}.get(kind,{}).get(c,1)
        if swing and abs(t%1-.5)<.02:t+=swing
        ev[c].append((max(0,t+R.gauss(0,h)),y,int(max(8,min(112,v+R.gauss(0,2.5)))),du))
    low=lambda pc:pc+36 if pc<=8 else pc+24
    # 各セクションのフレーズを先に決める（Aが戻ってきたら同じメロディ → 曲として覚えがある）
    mel={}
    for c in 'ABC':
        ce=R.sample(RH[kind],2);sh=[[R.choice([-3,-2,2,3,4]) for _ in range(6)] for _ in range(2)];out=[];p=65+R.randint(-2,3)
        for h in range(4):
            if h==3:cell,sp_=[[0],[0,1.5],[.5]][R.randrange(3)],sh[1]
            else:cell,sp_=ce[(h==1 and c!='A') or h==2],sh[h%2]
            for k,x in enumerate(cell):
                q=prog[c][h*2+int(x>=M)];tones={(q[0]+z)%12 for z in QS[q[1]][0]};col=(tones|({(key+z)%12 for z in MAJ}&{(q[0]+z)%12 for z in QS[q[1]][1]})) if k%2 else tones
                lo,hi=(57,73) if lead!=J_ else (55,71);p=s.near(p+sp_[k],col,lo,hi,p)
                nx=cell[k+1] if k+1<len(cell) else x+(2.5 if h<3 else 3.5);out.append((h*2*M+x,p,min(nx-x,3),k))
        mel[c]=out
    var=n;N=len(secs)*8;flat=[(si,c,b,prog[c][b]) for si,c in enumerate(secs) for b in range(8)]
    for i,(si,c,b,q) in enumerate(flat):
        t=i*M;nq=flat[i+1][3] if i+1<N else prog['A'][0];last=si==len(secs)-1;calm=last or (si%5==3);o=i%2
        ns=s.voic(1,q,50,66,4);r=low(q[0]);f5=6 if q[1] in('h','o') else 7;f=r+f5 if r+f5<46 else r+f5-12;nr=low(nq[0]);lv=[.94,1,1.03,.97][si%4]*(.88 if last else 1)
        third=ns[0]
        def hit(cn,x,du,v,ys,st=.018):
            for z,y in enumerate(ys):add(cn,t+x+z*st,y,v*lv,du,.006)
        def B(x,y,v,du):add(2,t+x,y,v*lv,du,.007)
        def D(x,y,v):add(9,t+x,y,v*lv,.2,.005)
        wide=sorted({low(q[0])+12,ns[0],ns[2],ns[3]})
        if kind=='bossa':
            pt=[[[(0,.9),(1.5,.9),(3,.8)],[(1,.9),(2.5,1.2)]],[[(0,.5),(1,.4),(2.5,1)],[(0,.5),(1.5,.9),(3,.8)]],[[(.5,.9),(2,.4),(3,.9)],[(.5,.4),(1.5,1.8)]]][var%3][o]
            for x,du in pt:hit(1,x,du,58 if x%1==0 else 51,ns)
            hit(4,0 if o==0 else .5,M*.9,40,wide)
            B(0,r,64,1.3);B(1.5,f,46,.4);B(2,f,60,1.3);B(3.5,nr,48,.4)
            for x,v in((0,38),(1.5,24),(2,42),(3.5,24)):D(x,36,v)
            if not calm:
                for x in((0,1.5,3) if o==0 else(1,2.5)):D(x,37,30)
            for k in range(8):D(k/2,70,[27,17,23,18][k%4])
        elif kind=='trio':
            # 左手の和音は短く、間をあけて。ギターは4つ切り
            for x,du in R.choice([[(0,1.4),(2.5,.5)],[(1.5,1.6)],[(.5,.4),(2,1.5)],[(0,2.8)]]):hit(1,x,du,50,[y-0 for y in ns[:4]],.006)
            if not calm:
                for x in range(4):hit(4,x,.42,34 if x%2==0 else 41,wide,.012)
            else:hit(4,0,3.6,40,wide,.03)
            w=[r,s.near(r+4,{(q[0]+z)%12 for z in QS[q[1]][0]},28,48,r),f,nr+R.choice([-1,1,2,-2])]
            for x,y in enumerate(w):B(x,y if y>27 else y+12,60 if x%2==0 else 56,.93)
            for x in range(4):D(x,40,38 if x%2 else 30)
            for x in(1,3):D(x,44,36)
            for x,v in((0,34),(1,42),(1.5,26),(2,34),(3,42),(3.5,26)):D(x,51,v*(.7 if calm else 1))
        elif kind=='waltz':
            if o==0:hit(1,1,.8,50,ns);hit(1,2,.8,44,ns)
            else:hit(1,1 if var%2 else .5,1.6,50,ns)
            for k,x in enumerate((0,.5,1,1.5,2,2.5)):   # もう1人は分散和音で流れを作る
                if not calm and si%2==1 or k%2==0:add(4,t+x,(wide+[ns[1]+12])[[0,1,2,3,2,1][k]%len(wide)],44 if k==0 else 37,1.3)
            B(0,r,64,1.9 if o else 2.7)
            if o:B(2,f if R.random()<.5 else nr+1,50,.9)
            for x,v in((0,40),(1,30),(2,32)):D(x,51,v)
            D(1,44,30);D(2,44,34);D(0,36,34)
            if not calm:D(1.5,38,22);D(0,40,30)
            for y in(ns[0]-12 if ns[0]>=55 else ns[0],ns[2],ns[3]):ev[3].append((t,y,34,M+.1))
        elif kind=='focus':
            # 同じ形のくり返しで流れを作る。2小節ごとに和音がゆっくり変わる
            for x,du,v in([(.5,.9,46),(2.5,1.2,44)] if var%2==0 else [(0,1.4,48),(1.5,.5,40),(3.5,.4,38)]):hit(1,x,du,v,ns,.004)
            os=[[0,2,1,3],[0,1,3,2,1],[3,1,2,0,2,1]][var%3]
            for k in range(8):
                if not calm or k%2==0:add(4,t+k/2,ns[os[(k+(b%2)*8)%len(os)]]+(12 if ns[0]<54 and k%4==3 else 0),50 if k%3==0 else 39,.6,.005)
            for x,v,du in((0,62,.8),(1.5,46,.4),(2.5,56,.8),(3.5,42,.3)):B(x,r if x!=3.5 or not o else nr,v,du)
            if not calm:
                for x in range(4):D(x,36,44)
                for x in(1,3):D(x,37,26)
            for k in range(8):D(k/2,82,[14,26,16,28][k%4])
            if b%2==0:
                for y in(ns[0]-12 if ns[0]>=55 else ns[0],ns[1],ns[2],ns[3]):ev[3].append((t,y,40,2*M+.1))
        elif kind=='soul':
            for x,du,v in([(0,1.2,58),(1.75,.5,48),(2.5,1.2,52)] if o==0 else [(0,.6,56),(.75,1,50),(2.5,.4,44),(3.25,.6,48)]):hit(1,x,du,v,ns,.004)
            if not calm:
                for x in((1,2.75,3) if var%2 else(.5,1.5,2.25,3.5)):hit(4,x,.14,50,ns[1:],.008)   # カッティング
            for x,y,v,du in((0,r,68,.7),(.75,r,48,.25),(1.75,f,54,.3),(2.5,r+12 if r<38 else f,58,.5),(3.5,nr-1 if o else f,52,.4)):B(x,y,v,du)
            for x,v in((0,56),(1.75,34),(2.5,50)):D(x,36,v)
            for x in(1,3):D(x,37 if calm or var%2 else 38,44)
            for k in range(16):
                if k%2==0 or R.random()<.6:D(k/4,42,[30,13,22,15][k%4])
        else:
            tr=[ns[1],ns[2],ns[3],ns[2]];g=low(q[0])+(12 if low(q[0])<40 else 0)
            for k in range(8):   # アコギのつまびき（親指が低音、ほかが和音）
                y=[g,ns[2],ns[1],ns[3],g+7 if g+7<56 else g-5,ns[2],ns[1],ns[3]][k] if var%2==0 else [g,ns[1],ns[3],ns[2],ns[1],g+7 if g+7<56 else g-5,ns[3],ns[2]][k]
                add(1,t+k/2,y,58 if k in(0,4) else 46,1.3)
            if not calm:
                for x,v in((0,42),(1,36),(1.5,34),(2.5,38),(3,36),(3.5,32)):hit(4,x,.7,v,ns if x%1==0 else ns[::-1],.012)
            else:hit(4,0,3.6,44,wide,.05)
            B(0,r,58,1.9);B(2,f if o else r,52,1.8)
            if not calm:
                for x,v in((0,40),(2.5,30)):D(x,36,v)
                for x in(1,3):D(x,39 if False else 37,28)
            for k in range(8):D(k/2,82,[24,15,26,15][k%4])
        # 8小節の終わりに小さなおかず
        if b==7 and not calm and M==4 and kind in('trio','bossa','soul'):
            for x in R.choice([(3,3.5),(2.5,3,3.5),(3.5,)]):D(x,38 if kind!='bossa' else 63,30)
        if b==0 and not last and si%4!=3:
            for x,y,du,k in mel[c]:add(0,t+x,y+(0 if si%4<2 or y>66 else 0),{'folk':62,'focus':50}.get(kind,66)+(5 if k==1 else 0),du+.1)
            if kind=='trio' and si%2:   # ピアノは和音をそえた弾き方に
                for x,y,du,k in mel[c]:
                    if du>=1:add(0,t+x,y-(5 if (y-5-key)%12 in MAJ else 4),46,du)
    st=INTRO[how];OFF=M if how=='pickup' else 0
    for c,k in((1,'w'),(2,'b'),(9,'d'),(0,'f'),(4,'s'),(3,'s')):ev[c]=[(t+OFF,y,v,du) for t,y,v,du in ev[c] if t>=st[k]*M-.2]
    A=prog['A']
    if how=='arp':
        for i in range(4):
            ns=s.voic(1,A[i],50,65,4);r=low(A[i][0])+12
            for x,y in zip(((0,.5,1,1.5,2,3) if M==4 else (0,.5,1,1.5,2)),[r,ns[0],ns[1],ns[2],ns[3],ns[1]]):ev[1].append((i*M+x+R.gauss(0,.012),y,58 if x==0 else 50,M-x))
    if how=='pickup':
        sc=[y for y in range(57,74) if (y-key)%12 in(0,2,4,7,9)];tg=min(range(len(sc)),key=lambda z:abs(sc[z]-mel['A'][0][1]))
        for x,z in zip((1.5,2,2.5,3.25),R.choice([(-3,-2,-1,1),(3,2,1,-1),(-2,0,-1,1)])):ev[0].append((x,sc[max(0,min(len(sc)-1,tg+z))],62,.6))
        ev[2].append((3.5,low(A[0][0])-1 if low(A[0][0])>28 else low(A[0][0])+2,48,.4))
    # 終わり: ホームの和音をのばす
    end=N*M+OFF;hm=(key%12,'6');ns=s.voic(1,hm,50,66,4)
    for z,y in enumerate(ns):ev[1].append((end+z*.07,y,50,5))
    ev[2].append((end,low(key%12),58,5));ev[0].append((end+.4,s.near(66,{(key+7)%12,(key+4)%12},60,72),50,4))
    T=480;tk=MidiTrack();mf=MidiFile(ticks_per_beat=T);mf.tracks.append(tk);e=[(0,0,Meta('set_tempo',tempo=bpm2tempo(bpm)))]
    bp=33 if kind=='soul' else 32;kit=0 if kind=='soul' else 40
    vols={'focus':(92,98,92,84,86,70),'bossa':(104,96,92,0,84,66),'trio':(112,92,90,0,80,70),'waltz':(108,100,90,58,92,74),'soul':(108,92,88,0,74,58),'folk':(112,90,88,0,78,70)}[kind]
    for c,p,pan,rev,vol in((0,lead,70,70,vols[0]),(1,wp,38,58,vols[1]),(2,bp,64,16,vols[2]),(3,pad or 49,64,90,vols[3]),(4,sp,94,60,vols[4]),(9,kit,60,36,vols[5])):
        e+=[(0,0,Msg('program_change',channel=c,program=p))]+[(0,1,Msg('control_change',channel=c,control=k,value=v)) for k,v in((10,pan),(91,rev),(7,vol))]
    for i in range(4):e.append((int((end-3+i)*T),0,Meta('set_tempo',tempo=bpm2tempo(bpm*(1-.05*(i+1))))))
    for c,l in ev.items():
        nx={}
        for t,y,v,du in sorted(l,reverse=True):
            a=int(max(0,t)*T);z=min(int((t+du)*T),nx.get(y,10**9)-2);nx[y]=a
            if z>a:e+=[(a,3,Msg('note_on',channel=c,note=int(y),velocity=int(max(8,min(112,v))))),(z,2,Msg('note_off',channel=c,note=int(y)))]
    last=0
    for a,_,m in sorted(e,key=lambda x:(x[0],x[1])):tk.append(m.copy(time=a-last));last=a
    f=f'h{d+1}-{n+1}';mf.save(f'chill/{f}.mid');nmL={0:'ピアノ',4:'エレピ',11:'ビブラフォン',24:'ガットギター',25:'アコギ',26:'ギター'}[lead]
    return dict(f=f,style=name,lead=nmL,sec=round((end+5)*60/bpm),how=how,bpm=bpm)
if __name__=='__main__':
    js=[song(d,n) for d in range(5) for n in range(4)];json.dump(js,open('five.json','w'),ensure_ascii=False);print([(x['f'],x['sec'],x['how']) for x in js],sum(x['sec'] for x in js)/60)
