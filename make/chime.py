# 選べる4つのチャイム（どれもアナウンス風の「音を順に鳴らす」形にしない）
import mido,subprocess,numpy as np
from mido import Message as M
O='/home/user/bgmyt/m/'
def out(w,n,L):subprocess.run(f'ffmpeg -v error -y -i {w} -af "highpass=f=110,lowpass=f=5200,aecho=0.8:0.5:70|130:0.16|0.1,loudnorm=I=-21:TP=-3,afade=t=out:st={L-1.8}:d=1.8" -t {L} -ar 44100 -ac 2 -b:a 112k {O}{n}.mp3',shell=True,check=True)
def midi(n,L,parts):
    t=mido.MidiTrack();m=mido.MidiFile(ticks_per_beat=1000);m.tracks.append(t);t.append(mido.MetaMessage('set_tempo',tempo=1000000));e=[]
    for c,(p,v,ns) in enumerate(parts):
        e+=[(0,0,M('program_change',channel=c,program=p)),(0,0,M('control_change',channel=c,control=91,value=100)),(0,0,M('control_change',channel=c,control=7,value=v)),(0,0,M('control_change',channel=c,control=64,value=127))]
        for x,y,vel in ns:e+=[(int(x*1000)+20,1,M('note_on',channel=c,note=y,velocity=vel)),(int(L*1000),2,M('note_off',channel=c,note=y))]
    l=0
    for a,_,x in sorted(e,key=lambda z:z[:2]):t.append(x.copy(time=a-l));l=a
    m.save(f'/tmp/{n}.mid');subprocess.run(f'fluidsynth -ni -q -r 44100 -g .7 -F /tmp/{n}.wav /usr/share/sounds/sf2/MuseScore_General_Full.sf2 /tmp/{n}.mid >/dev/null 2>&1',shell=True);out(f'/tmp/{n}.wav',n,L)
arp=[53,60,64,67,69,72,76]
midi('c1',5,[(46,110,[(i*.075,y,62-i*2) for i,y in enumerate(arp)]),(0,70,[(i*.075,y,44) for i,y in enumerate(arp[:5])])])          # ハープのポロロン
midi('c2',5,[(4,112,[(j*.012,y,58) for j,y in enumerate([55,58,62,65,69])]+[(.62+j*.02,y,64) for j,y in enumerate([53,57,60,64,67])]),(0,60,[(.62,72,46)])])  # エレピの和音ふたつ
midi('c3',5,[(108,118,[(0,72,58),(.2,69,50),(.62,76,60),(1.05,72,48),(1.05,60,46),(1.25,67,52)]),(46,60,[(0,53,40),(1.25,60,40)])])   # カリンバ
s=44100;t=np.arange(s*6)/s;x=sum(a*np.sin(2*np.pi*f*t+p)*np.exp(-t/d) for f,a,d,p in((349.2,.5,2.4,0),(350.1,.32,2.6,1),(698.9,.16,1.3,.4),(943,.12,.8,1.2),(1397,.04,.4,0)))*np.minimum(1,t/.012)  # 余韻のある鐘ひとつ
import wave
with wave.open('/tmp/c4.wav','wb') as w:w.setparams((1,2,s,0,'NONE',''));w.writeframes((x*.6*32767).clip(-32000,32000).astype('<i2').tobytes())
out('/tmp/c4.wav','c4',5.5)
