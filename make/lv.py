# 曲の音の強さを、低い音〜高い音の16段・1秒4回で書き出す（画面の光るメーター用）
import subprocess,json,numpy as np
from concurrent.futures import ThreadPoolExecutor as T
S=11025;H=S//4;ed=np.geomspace(55,3800,17)
def f(n):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'/home/user/samples/chill/{n}.mp3','-ac','1','-ar',str(S),'-f','f32le','-'],capture_output=True).stdout,'f4')
    k=len(x)//H-1;X=np.abs(np.fft.rfft(np.stack([x[i*H:i*H+4096] if i*H+4096<=len(x) else np.zeros(4096,'f4') for i in range(k)])*np.hanning(4096)))**2;fr=np.fft.rfftfreq(4096,1/S)
    B=np.stack([10*np.log10(X[:,(fr>=a)&(fr<max(b,a+4))].sum(1)+1e-6) for a,b in zip(ed,ed[1:])],1);lo,hi=np.percentile(B,8,0),np.percentile(B,99,0)
    return n,''.join(map(str,np.clip((B-lo)/(hi-lo+.1)*9,0,9).astype(int).ravel()))
with T(4) as p:json.dump(dict(p.map(f,[f'h{d}-{k}' for d in range(1,6) for k in range(1,5)])),open('lv.json','w'),separators=(',',':'))
