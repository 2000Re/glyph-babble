"""5種類の声。1本の動画に1種類だけ使い、回ごとに順番に回す(VOICES[(回-1) % 5])。
animal と robot は animalese.wav を使う。beep・glitch・8bit はここで作る音だけ(録音なし)。"""
import numpy as np
from .animalese import say, to_wav, SR

STEP = 0.075  # 1文字の長さ(秒)

def letters(s):
    """記号1文字ごとに A〜Z を割り当てる(英字はそのまま、ほかは文字コードから)。空白は間。"""
    out = ""
    for c in s:
        if c.isascii() and c.isalpha(): out += c
        elif c.isspace(): out += " "
        else: out += chr(65 + ord(c) % 26)
    return out

def env(n, a=0.005, r=0.02):
    e = np.ones(n); na, nr = int(a * SR), int(r * SR)
    e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr)
    return e

def animal(K):
    return say(letters(K), 1.6)

def beep(K):
    out = []
    for c in K:
        n = int(STEP * SR)
        if c.isspace(): out.append(np.zeros(n)); continue
        f = 400 + (ord(c) * 37) % 1400; t = np.arange(n) / SR
        out.append(0.35 * np.sin(2 * np.pi * f * t) * env(n, r=0.01) * (np.arange(n) < n * 0.8))
    return np.concatenate(out)

def glitch(K):
    """文字ごとに、ノイズ・潰したのこぎり波・高低の入れ替わり・どもり・ずり落ちのどれか。ときどき途切れる。"""
    rng = np.random.default_rng(sum(map(ord, K))); out = []
    for c in K:
        n = int(STEP * SR); t = np.arange(n) / SR
        if c.isspace(): out.append(np.zeros(n)); continue
        o = ord(c); kind = (o * 13) % 5; f = 80 + (o * 53) % 2400
        if kind == 0:
            hold = 2 + o % 12; x = np.repeat(rng.uniform(-1, 1, n // hold + 1), hold)[:n]
        elif kind == 1:
            x = np.round(((t * f) % 1 * 2 - 1) * 2) / 2
        elif kind == 2:
            x = np.sign(np.sin(2 * np.pi * np.where((t * 90).astype(int) % 2, f, f / 4) * t))
        elif kind == 3:
            m = n // 3; u = np.arange(m) / SR
            x = np.tile(np.sin(2 * np.pi * f * u) * np.linspace(1, 0, m), 3)[:n]; x = np.pad(x, (0, n - len(x)))
        else:
            ph = np.cumsum(f * np.linspace(1.5, 0.2, n)) / SR; x = np.sign(np.sin(2 * np.pi * ph))
        if rng.random() < 0.2: x[int(n * 0.4):int(n * 0.7)] = 0
        out.append(0.3 * x * env(n, a=0.001, r=0.004))
    return np.concatenate(out)

def robot(K):
    x = say(letters(K), 1.0); t = np.arange(len(x)) / SR
    y = x * np.sin(2 * np.pi * 60 * t) * 1.6
    d = int(0.012 * SR); y[d:] += 0.5 * y[:-d]
    return y

def chip(K):
    out = []
    for c in K:
        n = int(STEP * SR); t = np.arange(n) / SR
        if c.isspace(): out.append(np.zeros(n)); continue
        base = 110 * 2 ** (((ord(c) * 7) % 36) / 12)
        k = (t // 0.025).astype(int) % 3
        ph = np.cumsum(base * np.array([1, 1.26, 1.5])[k]) / SR
        out.append(0.18 * np.sign(np.sin(2 * np.pi * ph)) * env(n, r=0.01))
    return np.concatenate(out)

VOICES = [("animal", animal), ("beep", beep), ("glitch", glitch), ("robot", robot), ("8bit", chip)]
