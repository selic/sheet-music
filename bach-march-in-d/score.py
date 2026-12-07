"""March in D major, BWV Anh. 122, from the Notebook for Anna Magdalena Bach.
Cut time; both halves start with a quarter-note pickup and are repeated."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
from notation import Piece

META = dict(title='Марш ре мажор', composer='И. С. Бах',
            sub='из «Нотной тетради Анны Магдалены Бах» · alla breve · Allegro maestoso',
            bar=16, per_row=6, first=0, lead=12, tempo=112, slow=76, tmin=50, tmax=150)

def b(rh, lh):
    return [('R', 'm', rh), ('L', 'b', lh)]

D_BASS = 'D2/q D3/e C#3/e D3/q D2/q'
BARS = [
    b('A4/q', 'r/q'),                                                                  # pickup
    b('D5/q A4/h- B4/e C#5/e', 'D3/q G3/q F#3/q E3/q'),                               # 1
    b('D5/q A4/h- B4/e C#5/e', 'D3/q G3/q F#3/q E3/q'),
    b('D5/e E5/e F#5/e G5/e A5/e G5/e F#5/e E5/e', 'F#3/q D3/q C#3/q A2/q'),
    b('F#5/q D5/h- F#5/e E5/e', D_BASS),
    b('F#5/q D5/h- B4/e A4/e', D_BASS),                                               # 5
    b('B4/e G#4/e E5/q- E5/e D5/e C#5/e B4/e', D_BASS),
    b('A4/q. D5/e C#5/et B4/et C#5/et B4/e A4/e', 'C#2/q F#2/q D2/q E2/q'),
    b('A4/q E4/e A4/e C#5/e A4/e C#5/e E5/e', 'A2/q A2/e A2/e A2/e A2/e A2/e A2/e'),
    b('A5/h.', 'A2/q E3/q A3/q'),                                                      # 9 (three beats)
    b('E5/q', 'r/q'),                                                                  # pickup
    b('A5/q E5/h- F#5/e G#5/e', 'A3/q D4/q C#4/q B3/q'),                              # 10
    b('A5/q E5/h- F#5/e G#5/e', 'A3/q D4/q C#4/q B3/q'),
    b('A5/q G5/e F#5/e E5/e F#5/e G5/e E5/e', 'A3/q B3/q C#4/q A3/q'),
    b('F#5/q D5/q- D5/e A4/e B4/e C5/e', 'D4/q D3/e E3/e F#3/q D3/q'),
    b('B4/e D5/e E5/e F#5/e G5/e B4/e C#5/e D5/e', 'G3/q r/q r/q G#3/q'),
    b('C#5/e E5/e F#5/e G5/e A5/e C#5/e D5/e E5/e', 'A3/q r/q r/q A#3/q'),            # 15
    b('D5/e G5/e B5/e A5/e G5/e F#5/e E5/e D5/e', 'B3/q G3/q E3/q G3/q'),
    b('C#5/q A4/h- D5/e A4/e', 'A3/e A2/e A3/e G3/e F#3/e E3/e F#3/e D3/e'),
    b('B4/e A4/e G4/e F#4/e G4/e B4/e E5/e B4/e', 'G3/q r/q r/q G3/q'),
    b('C#5/e A4/e B4/e C#5/e D5/e E5/e F#5/e G5/e', 'A3/q r/q r/q G3/q'),
    b('A5/q D5/q F#5/e E5/e D5/e C#5/e', 'F#3/q B3/q G3/q A3/q'),                     # 20
    b('D5/q A4/e D5/e F#5/e D5/e F#5/e A5/e', 'D3/q D2/e D2/e D2/e D2/e D2/e D2/e'),
    b('D6/h.', 'D2/q A2/q D3/q'),                                                      # 22 (three beats)
]
F, P = 84, 58
DYN = {0: F, 10: P, 14: 62, 15: 68, 16: 74, 17: 80, 18: 86, 19: 90}
PIECE = Piece(META, BARS, [(0, 10, True), (10, 24, True)], DYN,
              gate=lambda d: 0.8 if d >= 4 else 0.94, role_vel={'m': 6, 'c': -8, 'b': -8})
