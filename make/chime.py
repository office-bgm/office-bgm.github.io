# お昼のチャイム（昔からある鐘のメロディ）。鐘の音をやわらかくして高音をおさえる
import mido,subprocess
from mido import Message as M
t=mido.MidiTrack();m=mido.MidiFile(ticks_per_beat=480);m.tracks.append(t);t.append(mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(72)))
e=[]
for c,p,v in((0,14,100),(1,0,60)):e+=[(0,M('program_change',channel=c,program=p)),(0,M('control_change',channel=c,control=91,value=80)),(0,M('control_change',channel=c,control=7,value=v))]
for i,y in enumerate([69,65,67,60,None,60,67,69,65]):
    if y:
        for c,o in((0,0),(1,-12)):e+=[(480*i,M('note_on',channel=c,note=y+o,velocity=80)),(480*i+1700,M('note_off',channel=c,note=y+o))]
l=0
for a,x in sorted(e,key=lambda z:z[0]):t.append(x.copy(time=a-l));l=a
m.save('/tmp/chime.mid')
subprocess.run('fluidsynth -ni -q -r 44100 -g .7 -F /tmp/chime.wav /usr/share/sounds/sf2/MuseScore_General_Full.sf2 /tmp/chime.mid >/dev/null 2>&1; ffmpeg -v error -y -i /tmp/chime.wav -af "lowpass=f=3200,highshelf=f=2000:g=-4,loudnorm=I=-19:TP=-3,afade=t=out:st=9.5:d=2" -t 11.5 -ar 44100 -b:a 112k chill/chime.mp3; ffmpeg -v error -y -f lavfi -i anullsrc=r=44100:cl=stereo -t 60 -b:a 32k chill/rest.mp3',shell=True)
