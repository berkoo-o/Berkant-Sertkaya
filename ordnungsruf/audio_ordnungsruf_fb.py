# Facebook-Fassung (88,3 s, Wunsch vom 11.12.2026: „für Facebook auf 89 Sekunden“): python3 audio_ordnungsruf_fb.py  (im Ordner ordnungsruf/)
# Ohne die Sätze „Das ist eine offizielle Rüge, die im Protokoll festgehalten wird. Wer während seiner Rede dreimal zur Ordnung
# gerufen wird, verliert das Wort.“ Geschnitten wird in den Sprechpausen: Stimm-Zeit 14,47 bis 22,47 s fällt weg (8,00 s).
# Das Bild wird im selben Abstand geschnitten (Video-Zeit 14,80 bis 22,80 s, weiche Überblendung), siehe STATUS.md.
# Führt audio_ordnungsruf.py unverändert aus und verschiebt dabei alle Geräusche; Ergebnis: mix_ordnungsruf_fb_music.flac und _fx.flac.
import os, sys, shutil, runpy, tempfile
import numpy as np
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'kit'))
import mix
A1, A2 = 14.47, 22.47; L = A2 - A1
def T(at): return at if at < A1 else (at - L if at >= A2 else None)
_init, _add, _write = mix.Mix.__init__, mix.Mix.add, mix.Mix.write
def init(self, OUT, END_V, *a, **k): _init(self, OUT - L, END_V - L, *a, **k)
def add(self, sig, at, g=1.0):
    t = T(at)
    if t is not None: _add(self, sig, t, g)
def write(self, name, voice='voice/voice.mp3', bed=None, **k):
    r, v = wavfile.read(voice); v = v.astype(np.float64); i1, i2, f = int(A1 * r), int(A2 * r), int(0.01 * r)
    ramp = np.linspace(1, 0, f); seam = v[i1:i1 + f] * ramp + v[i2:i2 + f] * (1 - ramp)
    vc = np.concatenate([v[:i1], seam, v[i2 + f:]])
    out = os.path.join(os.getcwd(), '_voice_fb.wav'); wavfile.write(out, r, vc.astype(np.float32))
    _write(self, name, voice=out, bed=bed, **k)
mix.Mix.__init__, mix.Mix.add, mix.Mix.write = init, add, write
tmp = tempfile.mkdtemp(prefix='ord_fb_'); os.symlink(os.path.join(HERE, 'voice'), os.path.join(tmp, 'voice')); os.chdir(tmp)
runpy.run_path(os.path.join(HERE, 'audio_ordnungsruf.py'), run_name='__main__')
for k in ('music', 'fx'): shutil.copy(os.path.join(tmp, f'mix_ordnungsruf_{k}.flac'), os.path.join(HERE, f'mix_ordnungsruf_fb_{k}.flac'))
shutil.rmtree(tmp)
