"""Erik Satie, Gymnopedie No. 1 (1888). D major, 3/4, Lent et douloureux.
Left hand: bass note on beat 1, chord on beat 2. Right hand: melody."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
from notation import Piece

META = dict(title='Гимнопедия № 1', composer='Э. Сати',
            sub='ре мажор · 3/4 · Lent et douloureux',
            bar=12, per_row=13, first=1, lead=0, tempo=72, slow=54, tmin=40, tmax=100)

def g(bass, chord, mel=None):
    bar = [('L', 'b', bass + '/h.'), ('L', 'c', 'r/q ' + chord + '/h')]
    if mel:
        bar.append(('R', 'm', mel))
    return bar

def q(a, b_, c):
    return '%s/q %s/q %s/q' % (a, b_, c)

G, D = ('G2', 'B3+D4+F#4'), ('D2', 'A3+C#4+F#4')
INTRO = [g(*G), g(*D), g(*G), g(*D)]
THEME = [g(*G, 'r/q F#5/q A5/q'), g(*D, q('G5', 'F#5', 'C#5')), g(*G, q('B4', 'C#5', 'D5')), g(*D, 'A4/h.')]
HELD = [g('G2', 'B3+D4', 'F#4/h.~'), g('D2', 'A3+C#4', 'F#4/h.~'),
        g('G2', 'B3+D4', 'F#4/h.~'), g('D2', 'A3+C#4', 'F#4/h.')]
MIDDLE = [
    g('F#2', 'A3+C#4+F#4', 'C#5/h.'),                 # 17
    g('B1', 'B3+D4+F#4', 'F#5/h.'),
    g('E2', 'G3+B3', 'E4/h.~'),
    g('E2', 'B3+D4+G4', 'E4/h.~'),                    # 20
    g('D2', 'F3+A3+D4', 'E4/h.'),
    g('A1', 'A3+C4+E4', q('A4', 'B4', 'C5')),
    g('D2', 'G3+B3+E4', q('E5', 'D5', 'B4')),
    g('D2', 'D3+G3+B3+E4', q('D5', 'C5', 'B4')),
    g('D2', 'C3+E3+A3+D4', 'D5/h.~'),                 # 25
    g('D2', 'C3+E3+A3+D4', 'D5/h D5/q'),
    g('D2', 'A3+C4+F4', q('E5', 'F5', 'G5')),
    g('D2', 'A3+C4+E4+G4', q('A5', 'C5', 'D5')),
    g('D2', 'D3+G3+B3+G4', q('E5', 'D5', 'B4')),
    g('D2', 'C3+E3+A3+D4', 'D5/h.~'),                 # 30
    g('D2', 'C3+E3+A3+D4', 'D5/h D5/q'),
]

def ending(minor):
    f = 'F4' if minor else 'F#4'
    c = 'C4' if minor else 'C#4'
    return [
        g('E2', 'B3+E4+G4', 'G5/h.'),                                                  # 32 / 71
        (g('E2', 'A3+D4+F4+A4', 'F5/h.') if minor else g('F#2', 'A3+C#4+F#4', 'F#5/h.')),
        (g('E2', 'A3+C4+F4', q('B4', 'C5', 'F5')) if minor else g('B1', 'B3+D4+F#4', q('B4', 'A4', 'B4'))),
        (g('E2', 'C4+E4+A4', q('E5', 'D5', 'C5')) if minor else g('E2', 'C#4+E4+A4', q('C#5', 'D5', 'E5'))),
        (g('E2', 'A3+C4+F4+A4', q('E5', 'D5', 'C5')) if minor else g('E2', 'A3+C#4+F#4+A4', q('C#5', 'D5', 'E5'))),
        [('L', 'b', 'E2/h.'), ('L', 'c', 'r/q B2+A3/q E3+B3/q'),
         ('R', 'c', 'r/q D4/q D4+G4/q'), ('R', 'm', f + '/h.')],                       # 37 / 76
        [('L', 'b', 'A2+G3/h.'), ('R', 'm', 'C4+E4+A4+C5/h.')],
        [('L', 'b', 'D2+A2+D3/h.'), ('R', 'm', 'D4+%s+A4+D5/h.' % f)],                 # 39 / 78
    ]

HALF = INTRO + THEME + HELD + THEME + MIDDLE          # bars 1-31 / 40-70
BARS = HALF + ending(False) + HALF + ending(True)
assert len(BARS) == 78
DYN = {0: 48, 4: 52, 8: 58, 12: 52, 21: 58, 39: 46, 43: 52, 47: 58, 51: 52, 60: 58}
PIECE = Piece(META, BARS, [(0, 78, False)], DYN, gate=lambda d: 1.0,
              role_vel={'m': 10, 'c': -8, 'b': -4})
