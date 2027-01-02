# glyph-babble (YouTube: Can You Say This?)

顔文字や意味のない記号の羅列を、ことばにならない声で無理やり読ませる Shorts を作るためのリポジトリ。海外向け。

## 動画の形

- 縦 1080×1920。白い背景に黒い文字だけ。Shorts の画面に白い題名が重なるので、下のほう(1000px〜)をなめらかに暗くする(黒い背景も試したが、白に戻した)。
  記号は、右のボタンと下の題名にかからない範囲(上から 260〜1260px、左 60px・右 170px あける)に収める。日本語、声の名前、カラー絵文字は画面に出さない。
- 鳴っている記号が1文字ずつ跳ねる。
- 1本に声は1種類だけ。回ごとに順番に回す: animal → beep → glitch → robot → 8bit → animal …
- 奇数回は顔文字(`kaomoji.json` の 6000 個から 1 本 6 個ずつ順に。顔文字の回 1000 本で一回り)、偶数回は記号の羅列(`symbols.py`、回の番号を種にする)。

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

`kaomoji.json` の 6000 個(はじめは 2000 個。足したときも最初の 2000 個は変わらない)は `tools/make_kaomoji.py` が部品(腕・輪郭・目・口・ほお・飾り)を組み合わせて作ったもの。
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

## 投稿

- 題名は8つのパターン(`make_video.py` の `TITLES`。「How to pronounce ○○」「How do you say ○○?」など)を回の番号で順に使う。○○は、顔文字の回なら最初の顔文字、記号の回なら最初の16文字(`<` `>` は外す)。
- 宗教・国・政治の記号(☫ ☪ ✡ ✝ ☭ ☰ など)と、性・死・障害などを連想させる記号(⚣ ⚦ ⛼ ⛍ など)は使わない(`excluded.json`)。
  笑いの動画で読ませると、ばかにされたと感じる人がいるため。
  リクエストにあっても足さない。
- 絵文字にもなる文字(♎ ☃ ☯ ⚧ ♣ など。`emoji_like.json`)は、記号の候補から外している。動画の中では黒く描けるが、題名や説明欄では
  iPhone などがカラーの絵文字で出すため。リクエストにあっても足さない。題名を作るときにも念のため外す。
- 上げる直前に `tools/check_meta.py` で、題名と説明欄に使わない文字がないかを確かめる(あれば上げずに止めて Issue)。
  上げたあとの題名・説明欄は、Actions の audit で全部の回を調べられる。
- 説明欄の最後のハッシュタグは `#tts #shorts`(顔文字の回は `#tts #kaomoji #shorts`)。
- 説明欄に、読ませた文字の全文、回の番号(「Episode 9」の形。題名には入れない)、animalese.js のクレジットを入れる。カテゴリはエンターテイメント。
- サムネイル(縦 1080×1920)は `render/thumb.js` が作る。「Can you say this?」と、題名に入れた文字を大きく。動画の処理が終わってから API で設定する。
- cron-job.org が毎日(1日数回) `post.yml` を `scheduled=true` で起動する(下の手順5)。リポジトリ変数 `AUTO_POST` が `true` のときだけ動く。
  前の投稿から `MIN_HOURS`(なければ 20)時間たっていなければとばす。
- 回の番号は、上げた回(非公開も含む)のいちばん大きい番号 + 1(`next_episode.py`、`upload_history.json`)。
- 失敗すると Issue(post-failure、token-invalid)が開く。
- 起動そのものが来ないとき(cron-job.org が止まった、トークンが切れたなど)は、`watchdog.yml` が6時間おきに見て、
  最後の投稿から12時間以上たっていれば Issue(post-stalled)を開く。投稿が再開すれば自動で閉じる。
- 声の前後の無音は短く(前 0.05 秒、後ろ 0.25 秒)して、Shorts のくり返し再生で最後から最初へすぐつながるようにしている。

## 声ごとの再生リスト

`playlists.yml`(手で動かす)が `tools/playlists.py` で、声ごとの再生リスト(Animal Voice、Beep Voice、Glitch Voice、
Robot Voice、8-bit Voice)を作り、上げた回を入れる。ID は `playlists.json`。新しい回は `youtube_upload.py` が上げたときに入れる(1本 50 ユニット)。

## 再生数の記録

`daily-check.yml` が毎日 19:23 UTC(日本時間 4:23)に `stats.py` を動かし、`stats.json` と `stats.md` に書く。
回ごとの再生数(投稿から1日・3日・7日の値と今の値)、高評価数、コメント数(数だけ)、登録者数。
`stats.md` には、声・中身・題名のパターンごとの1日目の再生数の平均も出る。
- 作る前に、使う記号がすべて黒く出るかを Actions の上でも確かめる(1つでも外れたら止まる)。

## 自動投稿のセットアップ

### 1. YouTube チャンネル

新しいチャンネル(ブランドアカウント)を作る。

### 2. リフレッシュトークン(ローカルPCで一度だけ)

トークンの権限は `youtube.upload`(上げる)、`youtube.readonly`(チャンネルの確認・再生数)、`youtube`(声ごとの再生リストを作り、
上げた回を入れる)。`youtube` は 2027年1月に足した。足す前に取ったトークンでは再生リストに入れられない(上げるのは続く)。
Google Cloud の OAuth 同意画面の「データアクセス」にも、同じ3つを入れておく。

Google Cloud の OAuth クライアントは、地図で見る日本の地震(jishin-chizu)と同じものを使える。
そのときダウンロードした `client_secret_xxx.json` を使う。

```bash
pip install google-auth-oauthlib
```

```bash
python3 get_youtube_refresh_token.py client_secret_xxx.json
```

ブラウザが開いたら、アカウント選択で **新しいチャンネル** を選ぶ。最後に出る値を、次の Secrets に登録する。値はチャットなどに貼らない。

### 3. GitHub(Settings → Secrets and variables → Actions)

| 種類 | 名前 | 中身 |
|---|---|---|
| Secret | `YT_CLIENT_ID` | OAuth クライアント ID |
| Secret | `YT_CLIENT_SECRET` | OAuth クライアントシークレット |
| Secret | `YT_REFRESH_TOKEN` | 手順2で出た値 |
| Secret | `YT_CHANNEL_ID` | 手順2で出たチャンネル ID(違うチャンネルに上げないための確認) |
| Variable | `AUTO_POST` | `true` で定期投稿を動かす |
| Variable | `MIN_HOURS` | 前の投稿から何時間あけるか(なければ 20)。1日12回なら `1.5` |

### 4. 試す

Actions → post → Run workflow で、privacy を private にして1本上げる。うまくいったら `AUTO_POST` を `true` にする。

### 5. 定期投稿(cron-job.org)

- GitHub の定期実行(schedule)は遅れることがあるので、cron-job.org から workflow_dispatch で起動する。
- 起動の中身: `POST https://api.github.com/repos/2000Re/glyph-babble/actions/workflows/post.yml/dispatches`、
  本文は `{"ref":"branch","inputs":{"scheduled":"true"}}`(このリポジトリの既定のブランチは `branch`)。
- ヘッダー: `Authorization: Bearer <トークン>`、`Accept: application/vnd.github+json`。
  トークンは、このリポジトリの Actions だけを動かせる GitHub のトークン(Fine-grained、Actions: Read and write)。
- 1日12回: cron-job.org の `47 */2 * * *`(ジョブの時刻は Asia/Tokyo。日本時間の 0:47、2:47、…、22:47)で起動する。`MIN_HOURS` は `1.5`(投稿は起動の数分後に記録されるので、2 にすると次の起動がとばされる)。
  はじめは1日6回(`47 */4 * * *`、`MIN_HOURS` は `3`)だった。動画づくりと投稿で3〜5分ほどかかる。
- アップロードの API の上限は、ほかの操作とは別に1日100回(1回1ユニット、2026年6月から)なので、12回なら余裕がある(ほかの操作も1本あたり約53ユニットで、1日10,000ユニットのうち約640)。
- `AUTO_POST` が `true` のときだけ動き、公開で投稿する。失敗した日は、次の日の起動でやり直す。

## リクエストの回

コメントで「これを読ませて」と来た文字は、次のようにして足す(読ませる文字だけを書く。コメントの本文や書いた人の名前は書かない)。

```
python3 tools/add_request.py "読ませる文字"
```

GitHub からは、Actions の「add-request」を開いて「Run workflow」を押し、読ませる文字を入れる(同じ確認をしてから足し、コミットする)。

- 全部の文字が黒く出るかを確かめ、カラー絵文字などがあれば足さない(Playwright が要る)。600 文字まで。
- 並べ方は自動で決まる(空白のない13文字以上のかたまりがあれば記号の並べ方、なければ顔文字の並べ方)。`--style kaomoji` か `--style symbols` で決めることもできる。
- `requests.json` に足して push すると、次の回(声はいつもの順番)でその文字を読む。古いものから1回1件。
- 説明欄に「Requested in the comments. Thank you!」が入る。使ったリクエストには回の番号が入り、投稿のあとにコミットされる。
- 試しの実行(dry_run)では使ったことにならない。
