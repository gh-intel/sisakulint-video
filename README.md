# sisakulint-video

sisakulint の機能を見せる短い動画（1920 × 1080、25 fps、H.264 + AAC）を、sisakulint の build を実際に走らせた出力から作る。形は、冒頭の段の図、左が「操作」（端末）、右が「表示」、下に字幕、読み上げの音声。

画面の端末に出る行は、すべて `capture.sh` が sisakulint を走らせた出力である。手で書いた出力を画面に出さない。

## 作る

```sh
./make.sh call-path <sisakulint の binary>            # out/call-path/call-path.mp4
./make.sh call-path <sisakulint の binary> --still 3 30  # out/call-path/still-3.png など（配置の確認）
```

初回は `.venv/`（Python 3.12、`tools/requirements.txt`）と `render/node_modules/` を作る。Open JTalk の辞書は初回の読み上げで取得される。

要るもの: `uv`、Node（`npm`）、`ffmpeg`、`jq`、Chromium（`$CHROMIUM`、無ければ `~/.cache/ms-playwright/chromium-*/chrome-linux64/chrome` の最も新しいもの）、日本語のフォント（Noto Sans CJK JP）。

## 中身

| 場所 | 役目 |
|---|---|
| `make.sh` | 1 本の動画を作る: capture → 読み上げ → 画面の書き出し |
| `videos/<名前>/capture.sh` | fixture に sisakulint を走らせ、場面ごとの transcript（`$ コマンド`、出力、`$ echo $?` と終了コード）を `out/<名前>/` に書く |
| `videos/<名前>/scenes.py` | 絵コンテ。場面ごとの字幕（`sub`）と読み上げの文（`say`）、page が読む data（`load_data`） |
| `videos/<名前>/page.html` | 画面。`window.setT(秒)` でその時刻の画面を描く |
| `fixtures/<名前>/` | sisakulint を走らせる説明用の repository |
| `tools/narrate.py` | 場面ごとに Open JTalk で読み上げ、`narration.wav` と `data.js`（場面の時刻、版、transcript）を書く。場面の長さは読み上げの長さ + 前 0.6 秒 + 後 1.0 秒 |
| `render/render.js` | Chromium で 1 コマずつ撮り、ffmpeg で `narration.wav` と合わせて mp4 にする |
| `out/` | 作ったもの（git に入れない） |

## 読み上げの文

Open JTalk は英字を 1 文字ずつ読む（`sisakulint` → エスアイエス…）。`say` には英語の語をカタカナで書く（シサクリント、ファインディング、コールパス、ジェイソン、サリフ、エーヤムル など）。字幕の `sub` は英語の名前のまま書く。

## 動画を足す

`videos/<名前>/` に `capture.sh`・`scenes.py`・`page.html` を、`fixtures/<名前>/` に fixture を置き、`./make.sh <名前> <binary>` を走らせる。`call-path` を写して変えるのが早い。

## 今の動画

`v0.4.2` は v0.4.1 と並べて走らせるので、`SISAKULINT_OLD=<v0.4.1 の binary> ./make.sh v0.4.2 <v0.4.2 の binary>` で作る。

| 名前 | 中身 | 長さ |
|---|---|---|
| `call-path` | composite action の中の Finding の call path（text・JSON の `call_paths`・SARIF の `codeFlows`）と、`--read-all` で呼び出し元だけを名指したときの報告（上流 #853・#856） | 約 69 秒 |
| `v0.4.2` | v0.4.2 の release: call path、`--read-all`、決して走らない step を報告しない（v0.4.1 と比べる）、self-hosted-runner の rule のエラーの直し（v0.4.1 と比べる）、ほかの変更 | 約 74 秒 |
| `v0.4.2-en` | `v0.4.2` の英語版（同じ fixture と出力、字幕・読み上げ・画面の見出しが英語） | 約 59 秒 |

## 読み上げの声とライセンス

読み上げは pyopenjtalk（MIT）が同梱する HTS Voice "Mei"（© 2009-2013 Nagoya Institute of Technology, MMDAgent Project Team）で作る。声は Creative Commons Attribution 3.0（https://creativecommons.org/licenses/by/3.0/）なので、作った動画には声の名前と作者とライセンスを出す。どの動画も右下の帯に声の名前と CC BY 3.0 を、締めの場面に作者とライセンスの URL を出す。新しい動画の `page.html` もこの 2 つを残す。

Open JTalk（修正 BSD）と辞書（NAIST と UniDic Consortium の BSD 系）は、このリポジトリでは再配布しない（pyopenjtalk の wheel と初回の取得に任せる）。

## 英語の動画

英語の動画は `scenes.py` に `TTS = ("piper", "voices/en_US-ljspeech-high.onnx")` を書き、Piper（`piper-tts`、GPL-3.0-or-later、このリポジトリには入れず `tools/requirements.txt` で取る）で読み上げる。声 en_US-ljspeech は LJ Speech（public domain）で学習されたもので、表示の義務は無いが、動画の右下と締めに声の名前を出す。声の file（約 110 MB）は git に入れないので、先に取る:

```sh
mkdir -p voices && for f in en_US-ljspeech-high.onnx en_US-ljspeech-high.onnx.json; do curl -fsSL -o voices/$f https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/ljspeech/high/$f; done
```

Piper は英語の綴りの規則で読むので、`sisakulint` を `s ɪ s ɐ k j ʊ l ɪ n t`（「キュ」）と読む。英語の `say` には `Sisakoolint` と書く（字幕の `sub` は `sisakulint` のまま）。綴りの読みは `PiperVoice.load(<声の file>).phonemize(<文>)` で確かめられる。

別の動画の fixture を使う動画は、`videos/<名前>/FIXTURES` にその fixture の名前を書く（`v0.4.2-en` は `v0.4.2`）。

