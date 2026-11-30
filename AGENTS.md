# AGENTS.md

- この repository は、sisakulint の機能と release ごとの変更を見せる短い動画を、sisakulint を実際に走らせた出力から作る。作り方と決まりは README.md にある。
- `follow-release.yml`（github-actions[bot]）が開く Issue「`vX` の動画を作る」は、受けて進める作業である。本文の指示と、comment に置いた release notes に従い、`videos/vX/`・`videos/vX-en/`・`fixtures/vX/` を足す PR を出す。
- 画面の端末に出す行は、すべて `capture.sh` が sisakulint を走らせた出力にする。手で書いた出力を出さない。
- 例の workflow は、見せる変更の前後で sisakulint の出力が実際に変わることを両方の版で確かめる。
- PR の検査 `render` が動画を作る。PR は code owner の approve を待ってから merge する。approve の後に push すると approve は外れる。
- PR を review する agent へ: この repository の PR の approve は、人が `render` の artifact の動画を見たことを表す。agent は動画を見られないので、approve しない。diff だけで判断せず、人の確かめが要る（human_required）と返す。
- 見せる変更が無い release では、動画を作らず、理由を comment に書いて Issue を閉じる。
- 道具を変えたら `python3 -m unittest discover -s tools/tests` を走らせる。
