# 10:00のコーヒー休憩の合図。画面を見なくても気づけるように、ほかのチャイムと同じ大きさにする
# 「ポコポコッ、ポコポコッ」とコーヒーがわく音のあとに、やわらかい和音をひとつ
import numpy as np,wave,subprocess
s=44100;x=np.zeros(int(s*5.6))
def put(at,b):i=int(at*s);x[i:i+len(b)]+=b
for o in(0,1.25):
    for at,f,v in((.05,300,.85),(.25,370,.7),(.42,330,.7),(.72,430,.9),(.88,520,.65)):
        t=np.arange(int(s*.3))/s;p=2*np.pi*np.cumsum(f*(1+.5*(1-np.exp(-t/.05))))/s
        put(o+at,(np.sin(p)+.2*np.sin(2*p))*np.minimum(1,t/.006)*np.exp(-t/.075)*v)
for at,f,v in((2.6,261.6,.4),(2.62,329.6,.36),(2.64,392,.34),(2.66,493.9,.26)):
    t=np.arange(int(s*2.9))/s;put(at,v*(np.sin(2*np.pi*f*t)+.2*np.sin(4*np.pi*f*t)*np.exp(-t/.4))*np.minimum(1,t/.015)*np.exp(-t/.9))
x/=abs(x).max()*1.3
for at,f in((1.35,349.2),(1.37,440)):  # 最後にやわらかい和音をひとつ
    t=np.arange(int(s*2.5))/s;b=.42*(np.sin(2*np.pi*f*t)+.2*np.sin(4*np.pi*f*t)*np.exp(-t/.3))*np.minimum(1,t/.02)*np.exp(-t/.7);i=int(at*s);x[i:i+len(b)]+=b
with wave.open('/tmp/coffee.wav','wb') as w:w.setparams((1,2,s,0,'NONE',''));w.writeframes((x*32767).astype('<i2').tobytes())
subprocess.run('ffmpeg -v error -y -i /tmp/coffee.wav -af "lowpass=f=3800,aecho=0.8:0.4:60|110:0.2|0.1,loudnorm=I=-20:TP=-3,afade=t=out:st=4.4:d=1" -t 5.4 -ar 44100 -ac 2 -b:a 112k /home/user/bgmyt/m/coffee.mp3',shell=True,check=True)
