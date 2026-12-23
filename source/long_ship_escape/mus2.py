import wave,numpy as np,sfx
def music(path, END, cd0, cd1):
    SR = sfx.SR; n = int(SR * END); mus = np.zeros(n); beat = 60 / 96
    def add(i, x, g):
        if 0 <= i < n: s = x[:n - i]; mus[i:i + len(s)] += g * s
    def pluck(f, d=0.45):
        L = int(SR * d); u = np.arange(L) / SR; return (np.sin(2 * np.pi * f * u) + 0.3 * np.sin(4 * np.pi * f * u)) * np.exp(-u / 0.16) * np.minimum(1, u / 0.003)
    def pad(f, d):
        L = int(SR * d); u = np.arange(L) / SR
        return sum(np.sin(2 * np.pi * f * m * u + m) / m for m in (1, 2, 3)) * np.minimum(1, u / 0.6) * np.minimum(1, (d - u) / 0.6)
    def kick():
        L = int(SR * 0.3); u = np.arange(L) / SR; return np.sin(2 * np.pi * (40 + 70 * np.exp(-u / 0.03)) * u) * np.exp(-u / 0.15)
    sc = [220.0, 261.63, 293.66, 329.63, 392.0, 440.0]; pat = [0, 2, 3, 1, 4, 3, 2, 5]; ch = [110.0, 87.31, 98.0, 82.41]
    for b in range(int(END / beat) + 1):
        t = b * beat; i = int(t * SR); lvl = 1.25 if cd0 <= t < cd1 else 1.0
        add(i, kick(), 0.35 * lvl * (b % 2 == 0))
        if b % 4 == 0: add(i, pad(ch[(b // 4) % 4], 4 * beat), 0.06 * lvl)
        add(i, pluck(sc[pat[b % 8]]), 0.05 * lvl)
        if cd0 <= t < cd1: add(int((t + beat / 2) * SR), pluck(sc[pat[(b + 3) % 8]] * 2, 0.2), 0.03)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mus * 0.9, -1, 1) * 32767).astype(np.int16).tobytes())
