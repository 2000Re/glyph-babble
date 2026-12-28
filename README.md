# glyph-babble

顔文字や意味のない記号の羅列を、ことばにならない声で無理やり読ませる Shorts を作るためのリポジトリ。海外向け。

## 動画の形

- 縦 1080×1920。白い背景に黒い文字だけ。日本語、声の名前、カラー絵文字は画面に出さない。
- 鳴っている記号が1文字ずつ跳ねる。
- 1本に声は1種類だけ。回ごとに順番に回す: animal → beep → glitch → robot → 8bit → animal …
- 奇数回は顔文字(`kaomoji.json` の 2000 個から 1 本 6 個ずつ順に。333 本で一回り)、偶数回は記号の羅列(`symbols.py`、回の番号を種にする)。

## 声

| 名前 | 作り方 |
|---|---|
| animal | animalese.wav の A〜Z の音をつなぐ(高め、pitch 1.6) |
| beep | 記号ごとの高さの「ピッ」(ここで作る音) |
| glitch | ノイズ・潰した波・どもり・途切れ(ここで作る音。動物の声は使わない) |
| robot | animal の声にうなりを重ねる(pitch 1.0) |
| 8bit | 四角い波のアルペジオ(ここで作る音) |

記号には、文字コードから A〜Z(や音の高さ)を割り当てる。同じ記号はいつも同じ音になる。

## 記号

`okchars.json` の記号だけを使う。`tools/make_pool.py` で候補を作り、`tools/colorcheck.js` でブラウザに描いて、
黒く出るものだけを残した(カラー絵文字になるもの・表示できないものは外す)。

```bash
python3 tools/make_pool.py && node tools/colorcheck.js pool.json okchars.json
```

## 顔文字

`kaomoji.json` の 2000 個は `tools/make_kaomoji.py` が部品(腕・輪郭・目・口・ほお・飾り)を組み合わせて作ったもの。
部品の文字はすべて `tools/colorcheck.js` で黒く出ると確かめてある。部品を足したら、作り直す:

```bash
python3 tools/make_kaomoji.py chars && node tools/colorcheck.js parts_chars.json parts_ok.json && python3 tools/make_kaomoji.py
```

## 作り方

```bash
python3 make_video.py 1
```

`out/1.mp4` ができる。Python 3(numpy)、Node.js と Playwright(Chromium)、ffmpeg、フォント DejaVu Sans と Noto Sans CJK が要る。

## 権利

- 声の素材 `voices/animalese.wav` は [animalese.js](https://github.com/Acedio/animalese.js) のもの。
  © 2014 Josh Simmons、[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。`voices/animalese-LICENSE.md` を参照。
  animal と robot の声に使っている。動画の画面には出さず、**説明欄に必ず書く**:
  `Voice (animal, robot): animalese.js by Josh Simmons, CC BY 4.0`
- beep・glitch・8bit はこのリポジトリのコードで作る音で、録音は使っていない。
- API キーや認証情報はコードに直書きしない。
