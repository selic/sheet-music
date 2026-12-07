"""Build a piece: player page, MIDI and (optionally) MP3 recordings.

Usage: python3 tools/build.py <piece-dir> [--audio [soundfont.sf2]]
The piece dir holds score.py exposing META and PIECE (see tools/notation.py).
Audio needs: numpy, tinysoundfont, ffmpeg. MIDI needs: mido.
"""
import importlib.util, json, os, subprocess, sys, wave

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 44100


def load(piece_dir):
    spec = importlib.util.spec_from_file_location('score', os.path.join(piece_dir, 'score.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.META, mod.PIECE


def page(piece_dir, meta, piece):
    ev = piece.score_events()
    cfg = dict(ev=[[e['t'], e['d'], e['p'], e['v'], 1 if e['h'] == 'R' else 0] for e in ev],
               bar=meta['bar'], perRow=meta['per_row'], first=meta['first'], total=piece.total,
               segs=piece.segs, pmin=min(e['p'] for e in ev), pmax=max(e['p'] for e in ev))
    html = open(os.path.join(HERE, 'player_template.html'), encoding='utf-8').read()
    rep = {'__TITLE__': '%s — %s' % (meta['title'], meta['composer']), '__H1__': meta['title'],
           '__SUB__': '%s · %s' % (meta['composer'], meta['sub']),
           '__TEMPO__': str(meta['tempo']), '__SLOW__': str(meta['slow']),
           '__TMIN__': str(meta['tmin']), '__TMAX__': str(meta['tmax']),
           '__CFG__': json.dumps(cfg, separators=(',', ':'), ensure_ascii=False)}
    for k, v in rep.items():
        html = html.replace(k, v)
    open(os.path.join(piece_dir, 'index.html'), 'w', encoding='utf-8').write(html)


def midi(piece_dir, meta, piece):
    import mido
    ev, _ = piece.events(True)
    mid = mido.MidiFile(ticks_per_beat=480)
    for hand, name in (('R', 'Right hand'), ('L', 'Left hand')):
        tr = mido.MidiTrack(); mid.tracks.append(tr)
        ch = 0 if hand == 'R' else 1
        tr.append(mido.MetaMessage('track_name', name=name, time=0))
        if hand == 'R':
            tr.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(meta['tempo']), time=0))
        tr.append(mido.Message('program_change', program=0, channel=ch, time=0))
        acts = []
        for e in ev:
            if e['h'] != hand:
                continue
            acts.append((int(round(e['t'] * 120)), 1, e['p'], e['v']))
            acts.append((int(round((e['t'] + e['d']) * 120)), 0, e['p'], 0))
        acts.sort(key=lambda a: (a[0], a[1])); last = 0
        for t, on, p, v in acts:
            tr.append(mido.Message('note_on' if on else 'note_off', note=p, velocity=v, channel=ch, time=t - last)); last = t
    mid.save(os.path.join(piece_dir, 'score.mid'))


def audio(piece_dir, meta, piece, sf2):
    import numpy as np, tinysoundfont
    ev, _ = piece.events(True)
    for bpm, name in ((meta['tempo'], 'tempo'), (meta['slow'], 'slow')):
        s16 = 60.0 / bpm / 4
        acts = []
        for e in ev:
            acts.append((0.4 + e['t'] * s16, 1, e['p'], e['v']))
            acts.append((0.4 + (e['t'] + e['d']) * s16, 0, e['p'], 0))
        acts.sort(key=lambda a: (a[0], a[1]))
        syn = tinysoundfont.Synth(samplerate=SR, gain=-3)
        syn.program_select(0, syn.sfload(sf2), 0, 0)
        chunks, pos = [], 0
        for t, on, p, v in acts:
            n = int(t * SR) - pos
            if n > 0:
                chunks.append(np.frombuffer(bytes(syn.generate(n)), dtype=np.float32).copy()); pos += n
            syn.noteon(0, p, v) if on else syn.noteoff(0, p)
        chunks.append(np.frombuffer(bytes(syn.generate(int(2.5 * SR))), dtype=np.float32).copy())
        a = np.concatenate(chunks); a = a / max(1e-9, np.abs(a).max()) * 0.89
        wav = os.path.join(piece_dir, name + '.wav')
        with wave.open(wav, 'wb') as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a * 32767).astype('<i2').tobytes())
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav, '-codec:a', 'libmp3lame', '-q:a', '4',
                        os.path.join(piece_dir, name + '.mp3')], check=True)
        os.remove(wav)
        print(name, round(len(a) / 2 / SR, 1), 's')


if __name__ == '__main__':
    d = os.path.abspath(sys.argv[1])
    meta, piece = load(d)
    page(d, meta, piece)
    midi(d, meta, piece)
    if '--audio' in sys.argv:
        i = sys.argv.index('--audio')
        audio(d, meta, piece, sys.argv[i + 1] if len(sys.argv) > i + 1 else '/usr/share/sounds/sf2/TimGM6mb.sf2')
    print('built', os.path.basename(d))
