# 12:00（下りる）と12:45（上がる）の軽いチャイム。木の音に、鈴のような音をうすく重ねる
import mido,subprocess
from mido import Message as M
for name,ns in(('noon',[77,72,69,65]),('back',[65,69,72,77])):
    t=mido.MidiTrack();m=mido.MidiFile(ticks_per_beat=480);m.tracks.append(t);t.append(mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(126)));e=[]
    for c,p,v in((0,12,112),(1,8,52),(2,0,62)):e+=[(0,M('program_change',channel=c,program=p)),(0,M('control_change',channel=c,control=91,value=88)),(0,M('control_change',channel=c,control=7,value=v))]
    for i,y in enumerate(ns):
        for c in(0,1,2):e+=[(480*i,M('note_on',channel=c,note=y,velocity=74-(c*6))),(480*i+(1900 if i==3 else 700),M('note_off',channel=c,note=y))]
    for y in(ns[0]-12 if name=='back' else 57,60):e+=[(1440,M('note_on',channel=2,note=y,velocity=50)),(3300,M('note_off',channel=2,note=y))]
    l=0
    for a,x in sorted(e,key=lambda z:z[0]):t.append(x.copy(time=a-l));l=a
    m.save(f'/tmp/{name}.mid')
    subprocess.run(f'fluidsynth -ni -q -r 44100 -g .7 -F /tmp/{name}.wav /usr/share/sounds/sf2/MuseScore_General_Full.sf2 /tmp/{name}.mid >/dev/null 2>&1; ffmpeg -v error -y -i /tmp/{name}.wav -af "highpass=f=120,lowpass=f=5000,loudnorm=I=-20:TP=-3,afade=t=out:st=3.4:d=1.2" -t 4.7 -ar 44100 -b:a 112k /home/user/bgmyt/m/{name}.mp3',shell=True)
