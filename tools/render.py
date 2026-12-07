"""Render a piece to MP3 and MIDI.

Usage: python3 tools/render.py <piece-dir> [soundfont.sf2]
The piece dir must contain score.py exposing events(repeats).
Needs: numpy, tinysoundfont, mido, ffmpeg.
"""
import numpy as np, tinysoundfont, mido, subprocess, sys, os
PIECE=os.path.abspath(sys.argv[1]) if len(sys.argv)>1 else os.getcwd()
SF2=sys.argv[2] if len(sys.argv)>2 else '/usr/share/sounds/sf2/TimGM6mb.sf2'
sys.path.insert(0,PIECE)
from score import events

SR=44100
def render(bpm, repeats, hands, wav):
    ev,total,_=events(repeats)
    ev=[e for e in ev if e['h'] in hands]
    s16=60.0/bpm/4
    lead=0.4
    acts=[]
    for e in ev:
        acts.append((lead+e['t']*s16,1,e['p'],e['v']))
        acts.append((lead+(e['t']+e['d'])*s16,0,e['p'],0))
    acts.sort(key=lambda a:(a[0],a[1]))
    syn=tinysoundfont.Synth(samplerate=SR,gain=-3)
    sf=syn.sfload(SF2)
    syn.program_select(0,sf,0,0)
    chunks=[]; pos=0
    for t,on,pp,v in acts:
        n=int(t*SR)-pos
        if n>0:
            chunks.append(np.frombuffer(bytes(syn.generate(n)),dtype=np.float32).copy()); pos+=n
        if on: syn.noteon(0,pp,v)
        else: syn.noteoff(0,pp)
    chunks.append(np.frombuffer(bytes(syn.generate(int(2.0*SR))),dtype=np.float32).copy())
    a=np.concatenate(chunks)
    a=a/max(1e-9,np.abs(a).max())*0.89
    pcm=(a*32767).astype('<i2')
    import wave
    with wave.open(wav,'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    return len(pcm)/2/SR

def midi(path,bpm):
    ev,total,_=events(True)
    mid=mido.MidiFile(ticks_per_beat=480)
    for hand,name in (('R','Right hand'),('L','Left hand')):
        tr=mido.MidiTrack(); mid.tracks.append(tr)
        tr.append(mido.MetaMessage('track_name',name=name,time=0))
        if hand=='R':
            tr.append(mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(bpm),time=0))
            tr.append(mido.MetaMessage('time_signature',numerator=2,denominator=4,time=0))
        tr.append(mido.Message('program_change',program=0,channel=0 if hand=='R' else 1,time=0))
        acts=[]
        for e in ev:
            if e['h']!=hand: continue
            t0=int(round((e['t']+8)*120)); t1=int(round((e['t']+e['d']+8)*120))
            acts.append((t0,1,e['p'],e['v'])); acts.append((t1,0,e['p'],0))
        acts.sort(key=lambda a:(a[0],a[1])); last=0
        for t,on,pp,v in acts:
            tr.append(mido.Message('note_on' if on else 'note_off',note=pp,velocity=v,channel=0 if hand=='R' else 1,time=t-last)); last=t
    mid.save(path)

if __name__=='__main__':
    for bpm,name in ((104,'tempo'),(66,'slow')):
        wav=os.path.join(PIECE,name+'.wav')
        d=render(bpm,True,'RL',wav); print(name,round(d,1),'s')
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i',wav,'-codec:a','libmp3lame','-q:a','3',os.path.join(PIECE,name+'.mp3')],check=True)
        os.remove(wav)
    midi(os.path.join(PIECE,'etude.mid'),104)
