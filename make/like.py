"""作業のじゃまをしないチルBGM。主旋律とソロはなし。和音・ベース・ごく小さな合いの手だけ"""
import random,json,mido
from mido import Message as Msg,MidiFile,MidiTrack,MetaMessage as Meta,bpm2tempo
from compose import Song,ch
BOSSA=['CM7 Am7 Dm7 G7','CM7 Em7 FM7 G7','FM7 Em7 Dm7 CM7','Em7 Am7 Dm7 G7','FM7 G7 Em7 Am7','CM7 FM7 Em7 Dm7','Dm7 G7 CM7 Am7']
LOFI=['FM7 Em7 Am7 CM7','Dm7 G7 CM7 Am7','FM7 Em7 Dm7 Am7','CM7 Em7 FM7 Em7','Am7 Dm7 FM7 Em7','FM7 CM7 Dm7 Em7']
DAY=[('ボサノバ',24,(116,120),'bossa'),('ローファイ',4,(84,90),'lofi'),('ボサノバ',24,(116,122),'bossa'),('ローファイ',4,(82,92),'lofi'),('カフェジャズ',0,(112,122),'jazz')]
CELL=[[.5,1.5,3],[1,1.5,2.5,4],[0,1.5,3,3.5],[1.5,2.5,3,4.5],[2,2.5,3.5,5]]
LCELL=[[1.5,2,3],[.5,1,2.5],[2,2.5,3.5,4],[1,2.5,3]]
KEYS=[[0,5,10,3],[5,0,8,2],[2,7,0,5],[7,2,10,0],[3,8,1,6]]
def song(d,n):
    R=random.Random(3100+d*10+n);name,prog,(b0,b1),kind=DAY[d];bpm=b0+(b1-b0)*n/3;key=KEYS[d][n]
    s=object.__new__(Song);s.R,s.meter,s.pv=R,4,{}
    tr=lambda l:[((r+key)%12,q) for r,q in map(ch,l.split())]
    la,lb,lc=[tr(x) for x in R.sample(BOSSA if kind in('bossa','jazz') else LOFI,3)];X=random.Random(77+d*10+n);ev={4:[],5:[],6:[],0:[],1:[],2:[],3:[],9:[]}
    def add(c,t,nn,v,dur,h=.015):
        v*={1:1.45,9:1.35}.get(c,1) if kind=='jazz' else 1;t=(t+(.12 if kind=='lofi' else .15) if kind in('lofi','jazz') and abs(t%1-.5)<.03 else t);ev[c].append((max(0,t+R.gauss(0,h)),nn,int(max(8,min(90,v+R.gauss(0,2)))),dur))
    def lay(c,t,nn,v,dur):ev[c].append((max(0,t+X.gauss(0,.012)),nn,int(max(8,min(100,v+X.gauss(0,2)))),dur))   # 厚みの層（元の演奏は変えない）
    bars=round(240/(240/bpm)/8)*8;mots=[(R.choice(LCELL if kind=='lofi' else CELL),[R.choice([-4,-2,2,3,4]) for _ in range(6)]) for _ in range(2)];pent={(key+x)%12 for x in(0,2,4,7,9)};mot=[(R.choice([1,1.5,2,2.5]),R.choice([0,1,2])) for _ in range(3)]
    for i in range(bars):
        t=i*4;blk=i//8;l=(la,la,lb,la,lc,lb)[blk%6];q=l[i%4];ns=s.voic(1,q,50,65,4);r=q[0]+36;r=r-12 if r>44 else r
        thin=blk==0 or blk==bars//8-1 or blk%5==4;sw=1+.06*((i%8)/7)
        add(3,t,ns[1],26,4.1,0);add(3,t,ns[3],22,4.1,0)          # うすい背景の音
        o=i%2
        # 厚み1: 反対側で鳴る2つめの和音楽器。上下に広い押さえ方で長くのばす
        lo5=[r+12 if r<40 else r,ns[0],ns[2],ns[3],ns[1]+12 if ns[1]+12<=72 else ns[1]]
        if blk>0:
            for z,y in enumerate(sorted(set(lo5))):lay(4,t+z*.035,y,[46,44,42,40,34][min(z,4)]*sw,3.7)
            if o and not thin:
                for y in ns[1:]:lay(4,t+2.5,y,32,1.4)
        # 厚み2: 低めのストリングスが下から支える
        if blk>0:
            for y,v in((r+12 if r<40 else r,40),(ns[0]-12 if ns[0]-12>=43 else ns[0],38),(ns[2],34),(ns[3],30)):lay(5,t,y,v,4.15)
        def hit(x,du,v,k=4):
            for z,y in enumerate(ns[:k]):add(1,t+x+z*.02,y,v*sw,du,.008)
        if kind=='groove':
            for x,du,v in([(0,1.2,48),(1.5,.8,40),(3,.8,42)] if o==0 else [(0,.8,46),(1.5,1.4,42),(3.5,.4,34)]):hit(x,du,v)
        elif kind=='jazz':
            for x,du,v in R.choice([[(0,1.4,46),(2.5,1,40)],[(1.5,1.6,44)],[(0,2.6,44)],[(.5,.6,38),(2,1.4,44)]]):hit(x,du,v)
        elif kind=='lofi':
            for x,du,v in([(0,1.4,48),(2.5,1.3,38)] if o==0 else [(0,.9,46),(1.5,2,40)]):hit(x,du,v)
        elif kind=='flow':
            for k,x in enumerate([0,2,1,3,2,1,3,2] if o==0 else [0,2,3,1,2,3,1,2]):
                if k%2==0 or R.random()<.85:add(1,t+k/2,ns[x],(46 if k in(0,3,6) else 36)*sw,1.1,.008)
        elif kind=='pick':
            for k,x in enumerate([0,2,1,3,1,2,3,1]):
                if k%2==0 or R.random()<.88:add(1,t+k/2,ns[x],(54 if k in(0,3,6) else 42)*sw,1.2,.008)
        elif kind=='bossa':
            for x,du in([(0,.9),(1.5,.9),(3,.8)] if o==0 else [(1,.9),(2.5,1.2)]):hit(x,du,48 if x%1==0 else 43,3)
        else:
            for x,du,v in([(.5,.5,44),(1.5,.9,46),(3,.7,42)] if o==0 else [(.5,.5,44),(2,.8,44),(3.5,.4,38)]):hit(x,du,v)
        if blk>0:
            f=r+7 if r+7<46 else r-5;nr=l[(i+1)%4][0]+36;nr=nr-12 if nr>44 else nr
            for x,y,v,du in dict(jazz=[(0,r,52,.95),(1,min(ns,key=lambda y:abs((y-24)-r-4))-24,46,.95),(2,f,50,.95),(3,nr+(R.choice([-1,1,2]) if kind=='jazz' else 0),46,.9)],lofi=[(0,r,54,1.3),(1.5,r,38,.4),(2.5,f,48,1.2)],groove=[(0,r,54,1.2),(1.5,r,40,.8),(2.5,f,46,1.1)],flow=[(0,r,50,1.8),(2,f,44,1.6)],pick=[(0,r,52,1.4),(1.5,f,40,.4),(2,f,46,1.6)],bossa=[(0,r,54,1.3),(1.5,f,40,.4),(2,f,50,1.3),(3.5,nr,42,.4)],off=[(0,r,54,.9),(1.5,f,42,.4),(2,r,48,.9),(3.5,nr,42,.4)])[kind]:add(2,t+x,y,v,du,.008)
        if not thin:
            for x,v in dict(jazz=[(0,22)],lofi=[(0,46),(2.5,38)]+([(1.5,24)] if o else []),groove=[(0,44),(2.5,36)],flow=[(0,34)],pick=[(0,36),(2,30)],bossa=[(0,36),(1.5,24),(2,38),(3.5,24)],off=[(0,42),(2,36)])[kind]:add(9,t+x,36,v,.2,.005)
            if kind in('groove','off','flow','lofi'):
                for x in(1,3):add(9,t+x,38,28 if kind!='flow' else 22,.2,.005)
            if kind=='bossa':
                for x in((0,1.5,3) if o==0 else(1,2.5)):add(9,t+x,37,20,.1,.005)
            if kind=='jazz':
                for x,v in((0,34),(1,44),(1.5,24),(2,34),(3,44),(3.5,24)):add(9,t+x,51 if n%2 else 40,v,.3,.005)
                for x in(1,3):add(9,t+x,44,34,.1,.005)
            else:
              for k in range(8):add(9,t+k/2,70 if kind in('pick','bossa') else 42,[20,13,18,14][k%4],.1,.005)
        # 小さなフレーズ: 2小節ひいて2小節休む。同じ動きをくり返すので耳に残りにくい
        if i%4==0 and blk>0 and blk%6!=4 and blk<bars//8-1:
            c,sh=mots[(blk%6)//2%2];p=65;top=71
            for k,x in enumerate(c):
                q2=l[(i+int(x>=4))%4];sc={(q2[0]+z)%12 for z in((4,7,11,2) if q2[1]=='M7' else (3,7,10,2) if q2[1]=='m7' else (4,9,2,7))}&{(key+z)%12 for z in(0,2,4,5,7,9,11)}
                p=s.near(p+sh[k],sc,58,top,p);nx=c[k+1] if k+1<len(c) else x+2
                add(0,t+x,p,(54 if kind!='lofi' else 53)+4*(k==1),min(nx-x+.2,2.2));lay(6,t+x,p,42,min(nx-x+.3,2.4));lay(6,t+x,p-12,30,min(nx-x+.3,2.4))
    T=480;tk=MidiTrack();mf=MidiFile(ticks_per_beat=T);mf.tracks.append(tk);e=[(0,0,Meta('set_tempo',tempo=bpm2tempo(bpm)))]
    top=(26 if n%2==0 else 0) if kind=='jazz' else 0 if kind=='bossa' or n%2==0 else 26
    for c,p,pan,rev,vol in((0,top,76,80,124),(1,prog,56,72,92),(2,32,64,20,88),(3,89,64,90,74),(4,4 if kind=='bossa' else 24 if kind=='lofi' else 26,92 if kind!='jazz' else 34,70,96 if kind=='bossa' else 88),(5,49,64,80,76),(6,11 if kind=='lofi' else 4,48,80,92),(9,40,62,40,66)):
        e+=[(0,0,Msg('program_change',channel=c,program=p))]+[(0,1,Msg('control_change',channel=c,control=k,value=v)) for k,v in((10,pan),(91,rev),(7,vol))]
    for c,l in ev.items():
        nxt={}
        for t,nn,v,du in sorted(l,reverse=True):
            a=int(t*T);b=min(int((t+du)*T),nxt.get(nn,10**9)-2);nxt[nn]=a
            if b>a:e+=[(a,3,Msg('note_on',channel=c,note=nn,velocity=v)),(b,2,Msg('note_off',channel=c,note=nn))]
    last=0
    for a,_,m in sorted(e,key=lambda x:(x[0],x[1])):tk.append(m.copy(time=a-last));last=a
    f=f'f{d+1}-{n+1}';mf.save(f'chill/{f}.mid');return dict(f=f,style=name,lead='',sec=round(bars*240/bpm))
if __name__=='__main__':
    js=[song(d,n) for d in range(5) for n in range(4)];json.dump(js,open('like.json','w'),ensure_ascii=False);print(len(js),sum(x['sec'] for x in js)/60,[x['sec'] for x in js])
