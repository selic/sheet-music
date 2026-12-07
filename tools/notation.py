"""Tiny text notation for piano pieces -> timed note events.

A piece is a list of bars. Each bar is a list of voices: (hand, role, "tokens").
  hand: 'R' or 'L'            role: 'm' melody, 'c' chord/inner voice, 'b' bass
  token: PITCHES/DUR[flags]   e.g.  F#5/q   B3+D4+F#4/h   r/q   D5/h.~
  DUR:   w h q e s (whole..sixteenth), '.' = dotted, 't' = triplet (et = triplet eighth)
  flags: ~ tie into the next token   ! staccato   - tenuto   > accent
Time unit everywhere: 1 = sixteenth note (quarter = 4).
"""
import re

STEP = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
DUR = {'w': 16, 'h': 8, 'q': 4, 'e': 2, 's': 1}


def pitch(name):
    m = re.fullmatch(r'([A-G])([#b]?)(-?\d)', name)
    if not m:
        raise ValueError('bad pitch ' + name)
    acc = {'#': 1, 'b': -1, '': 0}[m.group(2)]
    return 12 * (int(m.group(3)) + 1) + STEP[m.group(1)] + acc


def parse_token(tok):
    m = re.fullmatch(r'([^/]+)/([whqes])(\.?)(t?)([~!>\-]*)', tok)
    if not m:
        raise ValueError('bad token ' + tok)
    d = DUR[m.group(2)]
    if m.group(3):
        d *= 1.5
    if m.group(4):
        d *= 2 / 3
    ps = [] if m.group(1) == 'r' else [pitch(x) for x in m.group(1).split('+')]
    return ps, d, m.group(5)


class Piece:
    """bars: list of bars; sections: [(first_bar_index, last_bar_index_exclusive, repeat)]"""

    def __init__(self, meta, bars, sections, dyn, gate=None, role_vel=None):
        self.meta, self.bars, self.sections, self.dyn = meta, bars, sections, dyn
        self.gate = gate or (lambda d: 0.97)
        self.role_vel = role_vel or {'m': 8, 'c': -10, 'b': -6}
        self._compile()

    def _compile(self):
        lead = self.meta.get('lead', 0)
        t0, starts, out, base = lead, [], [], 60
        open_ties = {}
        for bi, bar in enumerate(self.bars):
            starts.append(t0)
            base = self.dyn.get(bi, base)
            lens = []
            for vi, (hand, role, toks) in enumerate(bar):
                t = t0
                for tok in toks.split():
                    ps, d, fl = parse_token(tok)
                    vel = base + self.role_vel[role] + (12 if '>' in fl else 0)
                    if '!' in fl:
                        sd = min(d * 0.5, 1.2)
                    elif '-' in fl or '~' in fl:
                        sd = d
                    else:
                        sd = d * self.gate(d)
                    for p in ps:
                        key = (hand, role, vi, p)
                        if key in open_ties:          # continuation of a tied note
                            ev = open_ties.pop(key)
                            ev['d'] = round(t - ev['t'] + sd, 3)
                        else:
                            ev = dict(t=round(t, 3), d=round(sd, 3), p=p,
                                      v=max(18, min(120, vel)), h=hand, b=bi)
                            out.append(ev)
                        if '~' in fl:
                            open_ties[key] = ev
                    t += d
                lens.append(round(t - t0, 3))
            if len(set(lens)) != 1:
                raise ValueError('bar %d: voices differ in length %s' % (bi, lens))
            t0 += lens[0]
        starts.append(t0)
        self.total = t0
        out.sort(key=lambda e: (e['t'], e['p']))
        self._ev = out
        self.segs = [[starts[a], starts[b], bool(r)] for a, b, r in self.sections]

    def events(self, repeats=True):
        """Events laid out on the played timeline (repeats unrolled when asked)."""
        out, off = [], 0
        for a, b, rep in self.segs:
            for _ in range(2 if (rep and repeats) else 1):
                for e in self._ev:
                    if a - 0.5 <= e['t'] < b - 0.5:
                        f = dict(e)
                        f['t'] = round(off + max(0, e['t'] - a), 3)
                        out.append(f)
                off += b - a
        out.sort(key=lambda e: (e['t'], e['p']))
        return out, off

    def score_events(self):
        return self._ev
