#!/bin/bash
# $1 = 1-01 など。MIDI → 録音音源で演奏 → 高音をやわらげて音量をそろえMP3に
SF=$(ls /usr/share/sounds/sf*/MuseScore_General*.sf? /usr/share/sounds/sf2/FluidR3_GM.sf2 2>/dev/null|head -1)
W=/tmp/bgm-$1.wav
fluidsynth -ni -q -r 44100 -g 0.6 -o synth.reverb.room-size=0.55 -o synth.reverb.level=0.5 -o synth.reverb.damp=0.5 -o synth.chorus.active=0 -F $W "$SF" out/$1.mid >/dev/null 2>&1
ffmpeg -v error -y -i $W -af "highpass=f=45,equalizer=f=3200:t=q:w=1:g=-3,highshelf=f=5500:g=-7,lowpass=f=11000,$2acompressor=threshold=-20dB:ratio=2:attack=25:release=250,loudnorm=I=-20:TP=-3:LRA=9,silenceremove=stop_periods=-1:stop_duration=2:stop_threshold=-55dB" -ar 44100 -b:a 96k out/$1.mp3; rm -f $W
