"""animalese.js (Josh Simmons) と同じやり方で、A〜Z の並びを声にする。
animalese.wav(CC BY 4.0、© 2014 Josh Simmons)は A〜Z の音が 0.15 秒ずつ並んだ 8 ビットの音。
1文字 0.075 秒。pitch で読む速さ(高さ)を変える。"""
import os, wave, numpy as np
SR = 44100
LIB = open(os.path.join(os.path.dirname(__file__), "animalese.wav"), "rb").read()

def say(letters, pitch=1.0):
    per_lib, per_out = int(0.15 * SR), int(0.075 * SR)
    out = []
    for c in letters.upper():
        if "A" <= c <= "Z":
            st = per_lib * (ord(c) - 65)
            out += [LIB[44 + st + int(i * pitch)] for i in range(per_out)]
        else:
            out += [127] * per_out
    return (np.array(out, float) - 128) / 128

def to_wav(path, x):
    with wave.open(str(path), "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767 * 0.9).astype(np.int16).tobytes())
