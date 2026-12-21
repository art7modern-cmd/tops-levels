"""Synthesised sound effects (no downloads): pop, click, whoosh, ding, coin, lock tick, thud, rumble, rise, boing, rattle, right, wrong."""
import numpy as np, wave

SR = 44100
rng = np.random.default_rng(7)

def env(n, a=0.004, d=0.1):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)

def lowpass(x, cut):
    """one-pole lowpass; cut can be an array (Hz per sample)"""
    cut = np.broadcast_to(np.asarray(cut, float), x.shape)
    k = 1 - np.exp(-2 * np.pi * cut / SR)
    y = np.empty_like(x); s = 0.0
    for i in range(len(x)):
        s += k[i] * (x[i] - s); y[i] = s
    return y

def tone(f0, f1, dur, d=0.08, a=0.003):
    n = int(SR * dur); t = np.arange(n) / SR
    f = f0 * (f1 / f0) ** (t / dur)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, a, d)

def pop(pitch=1.0):
    x = tone(950 * pitch, 260 * pitch, 0.11, d=0.045)
    n = int(SR * 0.012); x[:n] += rng.normal(0, 0.25, n) * np.linspace(1, 0, n)
    return 0.55 * x

def click():
    n = int(SR * 0.03); x = rng.normal(0, 1, n) * env(n, 0.0005, 0.004)
    return 0.35 * x + 0.3 * tone(2200, 1800, 0.03, d=0.008)

def whoosh(dur=0.38, up=True):
    n = int(SR * dur); t = np.arange(n) / n
    noise = rng.normal(0, 1, n)
    cut = (300 + 3200 * t) if up else (3500 - 3100 * t)
    x = lowpass(noise, cut) - lowpass(noise, cut * 0.25)
    shape = np.sin(np.pi * t) ** 1.6
    return 0.9 * x * shape / (np.abs(x).max() + 1e-9)

def ding(f=1320, d=0.6, v=0.4):
    n = int(SR * (d * 2.2)); t = np.arange(n) / SR
    x = sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t / (d / m ** 0.6)) for m, a in [(1, 1), (2.01, .35), (3.03, .15), (4.2, .07)])
    return v * x * np.minimum(1, t / 0.002)

def coin():
    a = ding(1976, 0.18, 0.3); b = ding(2637, 0.35, 0.3)
    out = np.zeros(len(b) + int(SR * 0.07)); out[:len(a)] += a; out[int(SR * 0.07):] += b
    return out

def thud():
    return 0.8 * tone(140, 60, 0.25, d=0.09)

def lock_tick():
    a = click(); b = 0.7 * tone(1600, 1200, 0.05, d=0.012)
    out = np.zeros(int(SR * 0.16)); out[:len(a)] += a; out[int(SR * 0.08):int(SR * 0.08) + len(b)] += b
    return out + np.pad(0.5 * tone(180, 90, 0.12, d=0.05), (0, len(out) - int(SR * 0.12)))

def rumble(dur=0.4):
    n = int(SR * dur); t = np.arange(n) / SR
    x = lowpass(rng.normal(0, 1, n), 160) * (0.6 + 0.4 * np.sin(2 * np.pi * 22 * t))
    x = x / (np.abs(x).max() + 1e-9)
    return 0.55 * x * np.sin(np.pi * t / dur) + 0.25 * np.sin(2 * np.pi * 55 * t) * np.sin(np.pi * t / dur)

def rise(dur=1.2, f0=280, f1=900):
    n = int(SR * dur); t = np.arange(n) / SR
    f = f0 * (f1 / f0) ** (t / dur)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * (1 + 0.3 * np.sin(2 * np.pi * 9 * t))
    return 0.16 * x * np.minimum(1, t / 0.08) * np.minimum(1, (dur - t) / 0.08)

def boing():
    n = int(SR * 0.6); t = np.arange(n) / SR
    f = 220 + 140 * np.exp(-t * 5) * np.sin(2 * np.pi * 9 * t)
    return 0.45 * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.003, 0.22)

def rattle(dur=0.6):
    out = np.zeros(int(SR * dur))
    for k in range(int(dur / 0.045)):
        c = click() * (0.6 + 0.4 * rng.random()); i = int(k * 0.045 * SR)
        out[i:i + len(c)] += c[:len(out) - i]
    return out

def right():
    a = ding(1047, 0.25, 0.32); b = ding(1568, 0.45, 0.32)
    out = np.zeros(len(b) + int(SR * 0.1)); out[:len(a)] += a; out[int(SR * 0.1):] += b
    return out

def wrong():
    n = int(SR * 0.42); t = np.arange(n) / SR
    sq = np.sign(np.sin(2 * np.pi * np.where(t < 0.18, 196, 147) * t))
    return 0.16 * lowpass(sq, 1800) * np.minimum(1, t / 0.005) * np.where(t < 0.4, 1, 0) * (1 - t / 0.42)

def drum_hit():
    return 0.7 * tone(160, 70, 0.3, d=0.1) + np.pad(0.2 * rng.normal(0, 1, int(SR * 0.02)) * np.linspace(1, 0, int(SR * 0.02)), (0, int(SR * 0.28)))

FX = dict(pop=pop, popS=lambda: 0.6 * pop(1.35), popB=lambda: 1.1 * pop(0.75), click=click,
          whoosh=whoosh, whooshD=lambda: whoosh(0.45, up=False), whooshS=lambda: 0.6 * whoosh(0.28),
          ding=ding, coin=coin, lock=lock_tick, rumble=rumble, rise=rise, boing=boing, rattle=rattle,
          right=right, wrong=wrong, drum=drum_hit)

def build(events, length, path):
    """events: list of (time_sec, fx_name, gain)"""
    out = np.zeros(int(SR * length) + SR)
    cache = {}
    for t, name, g in events:
        x = cache.setdefault(name, FX[name]())
        i = int(t * SR); seg = x[:len(out) - i]
        out[i:i + len(seg)] += g * seg
    out = out[:int(SR * length)]
    peak = np.abs(out).max()
    if peak > 0.95: out *= 0.95 / peak
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((out * 32767).astype(np.int16).tobytes())
    return out
