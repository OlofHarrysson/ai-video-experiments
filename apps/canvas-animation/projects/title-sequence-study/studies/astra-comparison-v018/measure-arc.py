# /// script
# dependencies = ["numpy", "scipy", "librosa"]
# ///
"""Per-window layout changes, lit area, loudness and beat alignment. usage: measure-arc.py VIDEO WINDOW_S"""
import sys, subprocess, numpy as np, librosa
from scipy.ndimage import gaussian_filter
v, win = sys.argv[1], float(sys.argv[2]); W, H = 320, 180
ff = lambda *a: subprocess.run(["ffmpeg", "-v", "quiet", "-i", v, *a, "-"], capture_output=True).stdout
F = np.frombuffer(ff("-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24"), np.uint8).reshape(-1, H, W, 3)
n, d = subprocess.run(["ffprobe","-v","error","-select_streams","v","-show_entries","stream=r_frame_rate","-of","csv=p=0",v],capture_output=True,text=True).stdout.strip().split("/")
fps = int(n) / int(d)
y = np.frombuffer(ff("-vn", "-ac", "1", "-ar", "22050", "-f", "f32le"), np.float32)
last, ch, lit = None, [], []
for i, x in enumerate(F):
    m = x.max(2).astype(np.float32); lit.append((m > 60).mean())
    if m.max() < 25: last = None; continue
    s = gaussian_filter(m, 1.5); s = (s - s.mean()) / (s.std() + 1e-6)
    if last is not None and (s * last).mean() < .6: ch.append(i / fps)
    last = s
ch, lit = np.array(ch), np.array(lit)
for a in np.arange(0, len(F) / fps, win):
    k = (ch >= a) & (ch < a + win); q = y[int(a*22050):int((a+win)*22050)]
    print(f"{a:6.1f}s  changes/s {k.sum()/win:5.1f}  lit {lit[int(a*fps):int((a+win)*fps)].mean():5.1%}" + (f"  loudness {20*np.log10(np.sqrt((q**2).mean())+1e-9):6.1f} dB" if len(q) else ""))
if len(y):
    a, b = 111, 131; seg = y[a*22050:b*22050]
    tempo, beats = librosa.beat.beat_track(y=seg, sr=22050, units="time"); beats += a; c = ch[(ch > a) & (ch < b)]
    p = np.median(np.diff(beats)); grid = np.interp(c, beats, np.arange(len(beats)))
    for name, k in (("beat", 1), ("half", 2), ("quarter", 4)):
        e = np.abs(grid*k - np.round(grid*k)) / k * p
        print(f"{a}-{b}s tempo {60/p:.1f}; changes within 25 ms of a {name}: {(e<.025).mean():.0%}, chance {min(1,.05/(p/k)):.0%}")
