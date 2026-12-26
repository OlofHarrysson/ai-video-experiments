"""Small drum, bass and noise synthesiser. Every function returns mono float arrays at 48 kHz."""
import numpy as np
from numba import njit
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt

SR = 48000
rng = np.random.default_rng(19)


def secs(s):
    return np.arange(int(round(s * SR))) / SR


def noise(n):
    return rng.standard_normal(n)


def band(x, lo=None, hi=None, order=2):
    if lo and hi:
        return sosfilt(butter(order, [lo, hi], "bandpass", fs=SR, output="sos"), x)
    return sosfilt(butter(order, lo or hi, "highpass" if lo else "lowpass", fs=SR, output="sos"), x)


def drive(x, amount, bias=0.0, over=4):
    """Soft clipping with oversampling, so the dirt is harmonics and not aliasing."""
    up = resample_poly(x, over, 1)
    y = np.tanh(amount * up + bias) - np.tanh(bias)
    return resample_poly(y, 1, over)[: len(x)] / np.tanh(amount)


def fold(x, amount, over=4):
    up = resample_poly(x, over, 1) * amount
    return resample_poly(np.sin(up * np.pi / 2), 1, over)[: len(x)]


def crush(x, hold, bits):
    y = np.repeat(x[::hold], hold)[: len(x)]
    q = 2 ** (bits - 1)
    return np.round(y * q) / q


@njit(cache=True)
def _saw(freq, sr):
    y, p = np.empty(len(freq)), 0.0
    for i in range(len(freq)):
        dt = freq[i] / sr
        v = 2 * p - 1
        if p < dt:
            t = p / dt
            v -= t + t - t * t - 1
        elif p > 1 - dt:
            t = (p - 1) / dt
            v -= t * t + t + t + 1
        y[i] = v
        p += dt
        if p >= 1:
            p -= 1
    return y


@njit(cache=True)
def _svf(x, fc, q, sr):
    lo, bp = np.empty(len(x)), np.empty(len(x))
    s1 = s2 = 0.0
    for i in range(len(x)):
        g = np.tan(np.pi * min(fc[i], sr * 0.45) / sr)
        k = 1 / q[i]
        a = 1 / (1 + g * (g + k))
        v1 = a * (s1 + g * (x[i] - s2))
        v2 = s2 + g * v1
        s1, s2 = 2 * v1 - s1, 2 * v2 - s2
        lo[i], bp[i] = v2, v1
    return lo, bp


def saw(freq, n=None):
    return _saw(np.broadcast_to(np.asarray(freq, float), (n,)).copy() if np.ndim(freq) == 0 else np.asarray(freq, float), SR)


def svf(x, fc, q=1.0):
    n = len(x)
    return _svf(x, np.broadcast_to(np.asarray(fc, float), (n,)).copy(), np.broadcast_to(np.asarray(q, float), (n,)).copy(), SR)


def tone(freq):
    return np.sin(2 * np.pi * np.cumsum(freq) / SR)


def kick(length=0.32, base=43, punch=1.0, dirt=1.5, decay=0.090):
    t = secs(length)
    f = base + 420 * punch * np.exp(-t / 0.0045) + 62 * np.exp(-t / 0.024)
    body = tone(f) * np.exp(-t / decay) * np.minimum(t / 0.0006, 1)
    click = band(noise(len(t)), 1800, 9000) * np.exp(-t / 0.0026) * 0.8
    y = drive(body * 1.15 + click * punch, dirt)
    grit = band(drive(body + 0.2 * click, 9), 180, 3200) * np.exp(-t / 0.05)
    y = y + 0.28 * grit
    return y * np.minimum((length - t) / 0.01, 1)


def quake(length=0.42, top=95, base=48, decay=0.13):
    """The heaviest hit: a short crack, then a low body that falls for a tenth of a second."""
    t = secs(length)
    low = tone(base + (top - base) * np.exp(-t / 0.045) + 700 * np.exp(-t / 0.0022)) * np.exp(-((t / decay) ** 1.4))
    crack = band(noise(len(t)), 300, 7000) * (np.exp(-t / 0.006) + 0.30 * np.exp(-t / 0.045))
    plate = metal(t, [(183, 0.5, 0.09), (311, 0.4, 0.08), (467, 0.3, 0.06), (709, 0.25, 0.05), (1130, 0.2, 0.03)])
    return (1.25 * drive(low * 1.2, 1.9) + 0.42 * drive(crack, 2.0) + 0.16 * drive(plate, 2.0)) * np.minimum((length - t) / 0.03, 1)


def bass(length, pitch, bite=0.5):
    """One dry, short note of the engine: saw and square through a filter that snaps shut."""
    t = secs(length)
    f = np.full(len(t), float(pitch))
    osc = 0.55 * saw(f) + 0.40 * np.tanh(5 * tone(f)) + 0.55 * tone(f)
    y = svf(osc, 150 + (350 + 1500 * bite) * np.exp(-t / (0.022 + 0.02 * bite)), 1.9)[0]
    return drive(y, 2.6, 0.12) * np.minimum(t / 0.0015, 1) * np.clip((length - t) / 0.010, 0, 1)


def clap(length=0.22, tone_lo=850, tone_hi=3000):
    t = secs(length)
    e = np.exp(-np.maximum(t - 0.024, 0) / 0.036) * (t >= 0.024)
    for s in (0, 0.0080, 0.0160):
        e = np.maximum(e, np.exp(-np.maximum(t - s, 0) / 0.0035) * (t >= s))
    return drive(band(noise(len(t)), tone_lo, tone_hi) * e * 1.6, 2.2)


def snare(length=0.13, pitch=190):
    t = secs(length)
    body = tone(pitch + 160 * np.exp(-t / 0.008)) * np.exp(-t / 0.030)
    rattle = band(noise(len(t)), 1600, 9000) * (np.exp(-t / 0.004) + 0.45 * np.exp(-t / 0.040))
    return drive(0.7 * body + 0.9 * rattle, 1.5)


def hat(length=0.05, decay=0.014, pitch=1.0):
    t = secs(length)
    metal = sum(np.sign(np.sin(2 * np.pi * f * pitch * t)) for f in (411, 609, 739, 1045, 1080, 1600)) / 6
    return band(metal + 0.5 * noise(len(t)), 7200, None, 4) * np.exp(-t / decay) * 1.6


def metal(t, partials):
    return sum(a * np.sin(2 * np.pi * f * t + f) * np.exp(-t / d) for f, a, d in partials)


def delayed(x, seconds, gain):
    d = int(seconds * SR)
    return np.r_[np.zeros(d), x[:len(x) - d]] * gain


def flap(weight=0.5, pitch=1.0):
    """One leaf of a split-flap board falling: a papery slap, a hollow body and a second contact as it settles."""
    t = secs(0.075)
    slap = band(noise(len(t)), 1100, 6500) * np.exp(-t / 0.0014)
    body = metal(t, [(640 * pitch, 0.55, 0.009), (1010 * pitch, 0.42, 0.007), (1530 * pitch, 0.22, 0.005)])
    once = 0.75 * slap + 0.8 * body + weight * tone(150 + 200 * np.exp(-t / 0.004)) * np.exp(-t / 0.014)
    return drive(once + delayed(once, 0.0085, 0.34), 1.6)


def relay(weight=0.3, pitch=1.0):
    """A relay closing: a hard snap, two contact bounces and the thump of what it moves."""
    t = secs(0.07)
    n = band(noise(len(t)), 1300, 11000)
    snap = sum(a * n * np.exp(-np.maximum(t - at, 0) / 0.0009) * (t >= at) for at, a in ((0, 1), (0.0064, 0.42), (0.0108, 0.22)))
    ring = metal(t, [(1130 * pitch, 0.24, 0.006), (1870 * pitch, 0.18, 0.004), (820 * pitch, 0.24, 0.008)])
    return drive(0.8 * snap + ring + weight * tone(140 + 260 * np.exp(-t / 0.003)) * np.exp(-t / 0.016), 1.8)


def lock(pitch=1.0, length=0.17):
    """Moving metal running into its stop, and the pawl that catches it 15 ms later."""
    t = secs(length)
    stop = band(noise(len(t)), 700, 9000) * np.exp(-t / 0.0022) + 0.9 * tone(105 + 170 * np.exp(-t / 0.005)) * np.exp(-t / 0.034)
    stop = stop + metal(t, [(543 * pitch, 0.34, 0.034), (871 * pitch, 0.30, 0.028), (1327 * pitch, 0.24, 0.022), (2210 * pitch, 0.17, 0.014), (3470 * pitch, 0.10, 0.008)])
    return drive(stop + delayed(stop, 0.015, 0.55), 2.0)


def press():
    """A printing press: tons coming down on paper, a plate that rings, and air let out on the way up."""
    t = secs(0.36)
    down = tone(56 + 150 * np.exp(-t / 0.014)) * np.exp(-((t / 0.11) ** 1.3)) + 0.85 * tone(148 + 70 * np.exp(-t / 0.01)) * np.exp(-t / 0.055)
    paper = band(noise(len(t)), 500, 5200) * (np.exp(-t / 0.007) + 0.30 * np.exp(-np.maximum(t - 0.020, 0) / 0.022) * (t > 0.020))
    plate = metal(t, [(207, 0.30, 0.080), (346, 0.22, 0.060), (533, 0.18, 0.045), (871, 0.14, 0.030), (1420, 0.10, 0.018)])
    air = band(noise(len(t)), 3500, 11000) * np.exp(-np.abs(t - 0.16) / 0.030) * 0.10
    return drive(1.3 * down + 0.7 * paper + plate, 2.2) + air


def chip(pitch=1.0):
    """A chip landing on a stack."""
    t = secs(0.06)
    once = band(noise(len(t)), 2500, 11000) * np.exp(-t / 0.0010) + metal(t, [(1480 * pitch, 0.35, 0.010), (2390 * pitch, 0.30, 0.008), (3870 * pitch, 0.20, 0.006)])
    return drive(once + delayed(once, 0.006, 0.4), 1.4) + 0.5 * tone(320 * pitch + 200 * np.exp(-t / 0.003)) * np.exp(-t / 0.010)


def tick(pitch=1.0):
    t = secs(0.012)
    return band(noise(len(t)), 3000, 12000) * np.exp(-t / 0.0011) + 0.4 * np.sin(2 * np.pi * 3400 * pitch * t) * np.exp(-t / 0.0015)


def suck(length, lo=300, hi=7000, curve=3.0):
    """Reversed noise that pulls into the next downbeat."""
    t = secs(length)
    x = t / length
    _, bp = svf(noise(len(t)), lo * (hi / lo) ** x, 1.6)
    return bp * x ** curve


def room(x, size=0.5, seed=3, lo=180, hi=6500):
    """What a mono sound leaves behind in a large hard space, as stereo without the sound itself."""
    t = secs(size)
    r = np.random.default_rng(seed)
    out = []
    for _ in range(2):
        tail = band(r.standard_normal(len(t)), lo, hi) * np.exp(-t / (size / 5)) * np.minimum(t / 0.004, 1)
        out.append(fftconvolve(x, tail / np.sqrt((tail ** 2).sum()))[: len(x) + len(t)])
    return np.stack(out, 1)


def hum(length, base=43.0):
    """A machine idling, in tune with the kick that comes later."""
    t = secs(length)
    drift = 1 + 0.05 * np.sin(2 * np.pi * 1.7 * t) + 0.9 * band(noise(len(t)), None, 7)
    parts = ((1, 0.9), (2, 1.0), (3, 0.55), (4, 0.30), (5, 0.16), (7, 0.08), (9, 0.05), (12, 0.03))
    x = drive(sum(a * np.sin(2 * np.pi * base * k * t + k * k) for k, a in parts) * 0.6, 1.6)
    room = band(noise(len(t)), 60, 900, 1) * 0.30 + band(noise(len(t)), 2500, 8000) * 0.035 * (1 + np.sign(np.sin(2 * np.pi * base * 2 * t)))
    return (0.6 * x + room) * drift


def roll(rates, length, hit):
    """A hit (mono or stereo) whose rate follows [(time, per second), ...] until the drum becomes a pitch."""
    t = secs(length)
    r = np.exp(np.interp(t, [a for a, _ in rates], np.log([b for _, b in rates])))
    starts = np.r_[0, np.where(np.diff(np.floor(np.cumsum(r) / SR)) > 0)[0]]
    out = np.zeros((len(t) + SR, *hit.shape[1:]))
    for s in starts:
        n = min(len(hit), int(1.5 * SR / r[s]))
        fade = np.minimum((n - np.arange(n)) / 64, 1)
        out[s:s + n] += (hit[:n].T * fade).T
    return out[: len(t)]


VOWELS = {  # three resonances of a throat, in Hz, and how loud each one is
    "oo": (310, 820, 2300, 1.0, 0.45, 0.10), "ow": (480, 900, 2450, 1.0, 0.70, 0.16), "ah": (760, 1180, 2650, 1.0, 0.85, 0.28),
    "aa": (690, 1720, 2500, 1.0, 0.80, 0.42), "er": (500, 1380, 1750, 1.0, 0.70, 0.50), "ee": (320, 2250, 3050, 0.8, 0.85, 0.60)}


def throat(length, pitch, mouth, choke=(), grit=3.0, rattle=0.5, breath=0.04, size=1.0, seed=1):
    """One filthy mono synth voice. pitch is [(time, Hz)], mouth is [(time, vowel)], choke is [(time, 0 closed .. 1 open)]. A larger size is a longer throat."""
    t = secs(length)
    r = np.random.default_rng(seed)
    f = np.exp(np.interp(t, [p[0] for p in pitch], np.log([p[1] for p in pitch])))
    f = f * (1 + 0.012 * band(r.standard_normal(len(t)), None, 14) * 30)
    osc = 0.75 * saw(f) + 0.45 * saw(f * 1.007) + 0.5 * np.tanh(6 * tone(f / 2)) + breath * r.standard_normal(len(t))
    flap = 1 - rattle * (0.5 + 0.5 * np.sign(tone(27 + 9 * band(r.standard_normal(len(t)), None, 5) * 60)))
    osc = drive(osc * (0.35 + 0.65 * flap), 2.2, 0.25)
    y = np.zeros(len(t))
    when = [m[0] for m in mouth]
    for k in range(3):
        fc = np.exp(np.interp(t, when, np.log([VOWELS[m[1]][k] / size for m in mouth])))
        loud = np.interp(t, when, [VOWELS[m[1]][k + 3] for m in mouth])
        y += svf(osc, fc, (7, 9, 7)[k])[1] * loud * (0.75, 1.45, 2.4)[k]
    y = y + 0.55 * svf(osc, 4300, 3.0)[1]  # teeth
    y = 1.5 * drive(y, grit, 0.35) + 0.30 * band(drive(osc, 2.0), None, 170)
    y = drive(fold(0.8 * y, 0.9) * 0.6 + 0.6 * y, 2.0, -0.15)
    y = y + 0.9 * band(y, 1400, None, 1)  # forward in the mix without being louder
    y = 0.8 * band(band(y, 38, None), None, 8200, 2)
    if choke:
        y = y * np.interp(t, [c[0] for c in choke], [c[1] for c in choke])
    return y * np.minimum(np.minimum(t / 0.002, 1), np.maximum((length - t) / 0.004, 0))


@njit(cache=True)
def envelope(y, attack, release):
    out, e = np.empty(len(y)), 0.0
    for i in range(len(y)):
        k = attack if y[i] > e else release
        e = k * e + (1 - k) * y[i]
        out[i] = e
    return out


@njit(cache=True)
def _gain(need, r):
    out, g = np.empty(len(need)), 1.0
    for i in range(len(need)):
        g = min(need[i], 1 - (1 - g) * r)
        out[i] = g
    return out


def limit(y, ceiling=0.89, look=0.0015, release=0.045):
    """Look-ahead peak limiter on the louder channel."""
    k = int(look * SR)
    peak = np.r_[np.abs(y).max(1), np.zeros(k)]
    need = np.minimum(1, ceiling / np.maximum(np.lib.stride_tricks.sliding_window_view(peak, k + 1).max(1), 1e-9))
    g = _gain(need, np.exp(-1 / (release * SR)))
    smooth = np.convolve(np.r_[np.full(k, g[0]), g], np.ones(k) / k, "valid")[: len(g)]
    return y * np.minimum(smooth, g)[:, None]
