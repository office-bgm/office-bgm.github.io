#!/bin/bash
SF=/usr/share/sounds/sf2/MuseScore_General_Full.sf2; W=/tmp/$1.wav; L=$2
fluidsynth -ni -q -r 44100 -g 0.7 -o synth.reverb.room-size=0.7 -o synth.reverb.level=0.6 -o synth.reverb.damp=0.55 -o synth.chorus.active=0 -F $W $SF chill/$1.mid >/dev/null 2>&1
if [[ $1 == none ]]; then X="vibrato=f=0.7:d=0.02,lowpass=f=6000,"; RA=0.02; else X=""; RA=0; fi
ffmpeg -v error -y -i $W -f lavfi -i "anoisesrc=color=pink:r=44100:a=$RA:d=$L" -filter_complex "[0:a]highpass=f=50,${X}equalizer=f=220:t=q:w=1:g=1.5,equalizer=f=3200:t=q:w=1.2:g=-2,highshelf=f=5000:g=-3,lowpass=f=9000,extrastereo=m=1.9:c=0,acompressor=threshold=-24dB:ratio=2.5:attack=30:release=400,loudnorm=I=-22:TP=-4:LRA=5,aresample=44100,aformat=channel_layouts=stereo[m];[1:a]highpass=f=400,lowpass=f=3500,aformat=channel_layouts=stereo[n];[m][n]amix=inputs=2:duration=first:normalize=0,afade=t=in:d=0.05,afade=t=out:st=$((L-3)):d=4" -t $((L+1)) -ar 44100 -b:a 112k chill/$1.mp3; rm -f $W
