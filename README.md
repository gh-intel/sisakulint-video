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
| `videos/<名前>/TITLE` | 文書の site に出す題（1 行） |
| `videos/<名前>/OLD_VERSION` | 版の動画が比べる前の sisakulint の版（`SISAKULINT_OLD` に入る binary の版） |
| `videos/<名前>/VERSION` | 名前が `v<版>`・`v<版>-en` でない動画が使う sisakulint の版（`call-path` は `0.4.2`） |
| `fixtures/<名前>/` | sisakulint を走らせる説明用の repository |
| `tools/narrate.py` | 場面ごとに Open JTalk で読み上げ、`narration.wav` と `data.js`（場面の時刻、版、transcript）を書く。場面の長さは読み上げの長さ + 前 0.6 秒 + 後 1.0 秒 |
| `render/render.js` | Chromium で 1 コマずつ撮り、ffmpeg で `narration.wav` と合わせて mp4 にする |
| `tools/videos.py` | 動画の名前・版・題・言語を、上の file と変わった path から決める（`changed`・`versions`・`meta`） |
| `tools/release_issue.py`・`tools/release-issue.md` | 新しい release の動画を頼む Issue の題・本文・comment を決める |
| `tools/pick-videos.sh`・`tools/ci-render.sh` | CI が作る動画を選び、その版の release の binary で作る |
| `out/` | 作ったもの（git に入れない） |

## 読み上げの文

Open JTalk は英字を 1 文字ずつ読む（`sisakulint` → エスアイエス…）。`say` には英語の語をカタカナで書く（シサクリント、ファインディング、コールパス、ジェイソン、サリフ、エーヤムル など）。字幕の `sub` は英語の名前のまま書く。

## 動画を足す

`videos/<名前>/` に `capture.sh`・`scenes.py`・`page.html`・`TITLE`（版の動画は `OLD_VERSION`、ほかは `VERSION` も）を、`fixtures/<名前>/` に fixture を置き、`./make.sh <名前> <binary>` を走らせる。`call-path` を写して変えるのが早い。

## CI と公開

| workflow | いつ | 何をする |
|---|---|---|
| `follow-release.yml` | 毎日 1 回と手動 | gh-intel/sisakulint の最新の release `vX` に動画（`videos/vX/`）も Issue「`vX` の動画を作る」（open と closed）も無ければ、その Issue を開く。本文は `tools/release-issue.md`、release notes は版ごとの comment。hikaevi がこの Issue を受けて動画の PR を出す |
| `render.yml` | すべての PR と手動 | PR が変えた動画（`videos/<名前>/` と、その fixture）を作り、mp4 と transcript を artifact に残す。動画を変えない PR は作らずに成功で終わる。main の ruleset はこの検査 `render` と、code owner の approve を要する |
| `publish.yml` | main への push と手動 | 版の動画（`v<版>`・`v<版>-en`）のうち、Release が無いか古いものを作り、Release `video-<名前>` に `<名前>.mp4` と `<名前>.json`（題・版・言語・長さ・`source`）を置く（既にあれば差し替える）。文書の site gh-intel/lint は build のときにこれらの Release を取り込む |

`publish.yml` は、push の差分でなく、Release の JSON の `source`（その動画か fixture を最後に変えた commit）と今の commit を比べて作る動画を選ぶ。待っている間に取り消された run や、失敗した run の動画は、次の push で作られる。

公開するのは版の動画だけである。`call-path` のような機能の動画は公開せず、共有の道具を変える PR で `render` が作る見本と、新しい動画の手本として repository に置く。

public の repository の schedule は、repository に 60 日 activity が無いと GitHub が止める。sisakulint の新しい release に Issue が開かないときは、Actions の画面で `follow-release` が止まっていないかを見る。

道具のテスト: `python3 -m unittest discover -s tools/tests`。

## 今の動画

`v0.4.2` は v0.4.1 と並べて走らせるので、`SISAKULINT_OLD=<v0.4.1 の binary> ./make.sh v0.4.2 <v0.4.2 の binary>` で作る。`v0.4.3` も同じく、`SISAKULINT_OLD=<v0.4.2 の binary> ./make.sh v0.4.3 <v0.4.3 の binary>` で作る。`v0.4.4` は `SISAKULINT_OLD=<v0.4.3 の binary> ./make.sh v0.4.4 <v0.4.4 の binary>` で作る。`v0.4.5` は `SISAKULINT_OLD=<v0.4.4 の binary> ./make.sh v0.4.5 <v0.4.5 の binary>` で作る。`v0.5.0` は `SISAKULINT_OLD=<v0.4.5 の binary> ./make.sh v0.5.0 <v0.5.0 の binary>` で作る。

| 名前 | 中身 | 長さ |
|---|---|---|
| `call-path` | composite action の中の Finding の call path（text・JSON の `call_paths`・SARIF の `codeFlows`）と、`--read-all` で呼び出し元だけを名指したときの報告（上流 #853・#856）。公開しない | 約 69 秒 |
| `v0.4.2` | v0.4.2 の release: call path、`--read-all`、self-hosted-runner の rule のエラーの修正（v0.4.1 と比べる）、ほかの変更（決して真にならない if の扱いを含む） | 約 61 秒 |
| `v0.4.2-en` | `v0.4.2` の英語版（同じ fixture と出力、字幕・読み上げ・画面の見出しが英語） | 約 50 秒 |
| `v0.4.3` | v0.4.3 の release: 新しい quality rule の private-key-in-secrets、unmasked-secret-exposure の見逃しの修正、envvar-injection の誤報の修正（どれも v0.4.2 と比べる） | — |
| `v0.4.3-en` | `v0.4.3` の英語版（同じ fixture と出力、字幕・読み上げ・画面の見出しが英語） | — |
| `v0.4.4` | v0.4.4 の release: untrusted-checkout が git fetch で pull request の head を checkout して走らせる所を新たに報告、fetch する ref が決まらないときの inconclusive、secrets-inherit の読んでいない local の callee の inconclusive（どれも v0.4.3 と比べる） | — |
| `v0.4.4-en` | `v0.4.4` の英語版（同じ fixture と出力、字幕・読み上げ・画面の見出しが英語） | — |
| `v0.4.5` | v0.4.5 の release: GitHub が止めた workflow の Finding の印 `workflow disabled`、新しい quality rule の never-true-job-if、docker/build-push-action の digest への code-injection の誤報の修正（どれも v0.4.4 と比べる） | — |
| `v0.4.5-en` | `v0.4.5` の英語版（同じ fixture と出力、字幕・読み上げ・画面の見出しが英語） | — |
| `v0.5.0` | v0.5.0 の release: 適用する修正を名前で選ぶ `--fix`、quality rule の指摘で exit code を変える `--add-rule` と `--fail-on-quality`、env に移した input を引数に渡す形の argument-injection の見逃しの修正（どれも v0.4.5 と比べる） | — |
| `v0.5.0-en` | `v0.5.0` の英語版（同じ fixture と出力、字幕・読み上げ・画面の見出しが英語） | — |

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

