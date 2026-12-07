"""Diabelli Etude (C major, 2/4, Allegretto) transcribed from the scan.
Units: 1 = sixteenth note, bar = 8 units."""
import json, sys

N = {'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def p(name):
    acc = 1 if '#' in name else 0
    return 12*(int(name[-1])+1) + N[name[0]] + acc

# note spec: (pitches, dur, artic)  artic: 's' staccato, 'l' legato, 'n' normal, 'a' accent(+normal), 'g' = grace before
def bar(*items): return list(items)
R = None  # rest

RH_A1 = [(['G5'],2,'s'),(['G5'],2,'s'),(['F#5'],2,'al'),(['G5'],1,'l'),(['A5'],1,'l')]
RH_A2 = [(['G5'],2,'s'),(['G5'],2,'s'),(['E5'],4,'n')]
RH_A3 = [(['F5'],2,'sg'),(['E5'],2,'s'),(['D5'],2,'s'),(['C5'],2,'s')]
RH_A4 = [(['C5'],4,'l'),(['B4'],2,'n'),(R,2,'')]
RH = [
 RH_A1, RH_A2, RH_A3, RH_A4,
 RH_A1, RH_A2,
 [(['D5'],2,'n'),(['D5'],2,'n'),(['C5'],1,'l'),(['B4'],1,'l'),(['A4'],1,'l'),(['B4'],1,'l')],
 [(['B4','D5'],4,'l'),(['C5'],2,'n'),(R,2,'')],
 # B
 [(['D5'],2,'s'),(['B5'],2,'s'),(['G5'],4,'a')],
 [(['D5'],2,'s'),(['C6'],2,'s'),(['A5'],4,'a')],
 [(['F#5'],2,'s'),(['F#5'],2,'s'),(['G5'],1,'l'),(['F#5'],1,'l'),(['E5'],1,'l'),(['F#5'],1,'n')],
 [(['G5'],2,'s'),(['B5'],2,'s'),(['D6'],2,'s'),(R,2,'')],
 [(['D5'],2,'s'),(['B5'],2,'s'),(['G5'],4,'n')],
 [(['D5'],2,'s'),(['C6'],2,'s'),(['A5'],4,'n')],
 [(['F#5'],2,'s'),(['F#5'],2,'s'),(['G5'],1,'l'),(['F#5'],1,'l'),(['E5'],1,'l'),(['F#5'],1,'l')],
 [(['G5'],3,'n'),(['F#5'],1,'l'),(['G5'],1,'l'),(['F#5'],1,'l'),(['G5'],1,'l'),(['F#5'],1,'l')],
 RH_A1, RH_A2, RH_A3, RH_A4,
 RH_A1,
 [(['G5'],2,'s'),(['G5'],2,'s'),(['C6'],4,'A')],
 [(['D6'],2,'s'),(['D6'],2,'s'),(['C6'],1,'l'),(['B5'],1,'l'),(['A5'],1,'l'),(['B5'],1,'l')],
 [(['C6'],2,'s'),(['E5','C6'],2,'s'),(['E5','C6'],2,'s'),(R,2,'')],
]
LH_A1 = [(['C4','E4'],2,'s'),(['C4','E4'],2,'s'),(['C4','D#4'],4,'n')]
LH_A2 = [(['C4','E4'],2,'s'),(['C4','E4'],2,'s'),(['C4','G4'],4,'n')]
LH_A3 = [(['C4','A4'],2,'s'),(['C4','G4'],2,'s'),(['C4','F4'],2,'s'),(['C4','E4'],2,'s')]
LH_A4 = [(['G3','E4'],4,'l'),(['D4'],2,'n'),(R,2,'')]   # G3 is sustained under the D (handled below)
LH_B1 = [(['G3','B3'],2,'l'),(['D4'],2,'l'),(['G3','B3'],2,'l'),(['D4'],2,'l')]
LH_B2 = [(['F#3','C4'],2,'l'),(['D4'],2,'l'),(['F#3','C4'],2,'l'),(['D4'],2,'l')]
LH_B3 = [(['A3','C4'],2,'l'),(['D4'],2,'l'),(['A3','C4'],2,'l'),(['D4'],2,'l')]
LH = [
 LH_A1, LH_A2, LH_A3, LH_A4,
 LH_A1, LH_A2,
 [(['F4','A4'],2,'s'),(['F4','A4'],2,'s'),(['G3','F4'],2,'s'),(['G3','F4'],2,'s')],
 [(['G3','F4'],4,'l'),(['C4','E4'],2,'s'),(R,2,'')],
 LH_B1, LH_B2, LH_B3, LH_B1,
 LH_B1, LH_B2, LH_B3,
 [(['G3','B3'],4,'n'),(R,4,'')],
 LH_A1, LH_A2, LH_A3, LH_A4,
 LH_A1,
 [(['C4','E4'],2,'s'),(['C4','E4'],2,'s'),(['A3','E4'],4,'A')],
 [(['F3','A3','D4'],2,'s'),(['F3','A3','D4'],2,'s'),(['G3','D4','F4'],2,'s'),(['G3','D4','F4'],2,'s')],
 [(['C4','E4'],2,'s'),(['C3'],2,'s'),(['C3'],2,'s'),(R,2,'')],
]
# dynamics per bar (base MIDI velocity)
P, MP, MF, F = 50, 62, 74, 92
DYN = [P,P,P,P-4, P,P,F,F-8,  F,F,F,F, P,P,P,P+6,  MF,MF,MF,MF-6, MF+6,MF+14,F,F]
assert len(RH)==24 and len(LH)==24 and len(DYN)==24
for h in (RH,LH):
    for i,b in enumerate(h): assert sum(d for _,d,_ in b)==8, (i+1)

def events(repeats=True):
    """-> list of dict(t, d, pitch, vel, hand, bar) with t,d in sixteenths (sounding duration d)"""
    order = list(range(8))*(2 if repeats else 1) + list(range(8,24))*(2 if repeats else 1)
    out=[]; bars=[]
    for k,bi in enumerate(order):
        t0=k*8; bars.append(bi+1)
        for hand,src in (('R',RH),('L',LH)):
            t=t0
            for ps,d,a in src[bi]:
                if ps is not None:
                    vel = DYN[bi] + (6 if hand=='R' else -8)
                    if 'a' in a: vel+=12
                    if 'A' in a: vel+=22   # sfz
                    if 's' in a: sd = min(d*0.5, 1.1)
                    elif 'l' in a: sd = d*1.02
                    else: sd = d*0.88
                    for name in ps:
                        dd = sd
                        if bi in (3,19) and hand=='L' and name=='G3': dd = 6*0.95   # dotted quarter bass
                        out.append(dict(t=t,d=round(dd,3),p=p(name),v=max(20,min(120,vel)),h=hand,b=bi+1))
                    if 'g' in a:  # acciaccatura G5 just before the beat
                        out.append(dict(t=t-0.35,d=0.4,p=p('G5'),v=max(20,vel-8),h=hand,b=bi+1))
                t+=d
    out.sort(key=lambda e:(e['t'],e['p']))
    return out, len(order)*8, bars

META = dict(title='Этюд', composer='А. Диабелли', sub='до мажор · 2/4 · Allegretto',
            bar=8, per_row=8, first=1, lead=0, tempo=104, slow=66, tmin=40, tmax=126)


class _Piece:
    """Adapter so tools/build.py can build this piece like the others."""
    total = 192
    segs = [[0, 64, True], [64, 192, True]]

    def score_events(self):
        return events(False)[0]

    def events(self, repeats=True):
        ev, total, _ = events(repeats)
        return ev, total


PIECE = _Piece()
