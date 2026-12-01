sisakulint v{x} が release された。v{x} で何が変わったかを見せる動画を、日本語と英語の 2 本作る PR を出してほしい。この Issue は `.github/workflows/follow-release.yml` が開いた。

## 作るもの

- `videos/v{x}/`: `capture.sh`、`scenes.py`、`page.html`、`TITLE`（頁に出す題、1 行）、`OLD_VERSION`（中身は `{p}`）
- `videos/v{x}-en/`: 英語版。`capture.sh`、`scenes.py`、`page.html`、`TITLE`、`OLD_VERSION`（中身は `{p}`）、`FIXTURES`（中身は `v{x}`）
- `fixtures/v{x}/`: sisakulint を走らせる例の repository

比べる前の版は v{p} である（v{x} より前で動画のある最も新しい版。無ければ v{x} の 1 つ前の release）。`capture.sh` は、v{x} の binary（第 1 引数）と v{p} の binary（`SISAKULINT_OLD`）の両方で同じ例を走らせる。PR の `render` の検査が 2 本の動画を作り、artifact に置く。

## 手本

- `videos/v0.4.2/` と `videos/v0.4.2-en/`、`fixtures/v0.4.2/`
- README の節「動画を足す」「読み上げの文」「英語の動画」「読み上げの声とライセンス」

## release notes

v{p} より後から v{x} までの release（下の一覧）が、動画の候補である。各 release の手書きの「## Notes」の節を、下に写した。上流の PR の番号（`#872` など）は、この節から取る。release notes の全文（commit の一覧を含む）は、この Issue の comment に版ごとに置いた。comment が読めないときは、release の頁を見る。

{release_links}

{release_notes}

## 変更の選び方

1 本の動画で見せる変更は 3〜4 個にする（v0.4.2 の動画は 4 つで約 61 秒）。次の順で選ぶ。

1. 利用者が見る出力の形が変わるもの（Report の新しい項目、CLI の flag の振る舞い）。
2. 新しい rule と新しい finding kind。
3. 誤報か見逃しの直しのうち、critical か high の Finding が出る・消えるもの。
4. 前の版で rule のエラーや exit code の誤りになっていた形が直ったもの。

見せる変更が 1 つも無ければ、動画を作らず、理由を comment に書いてこの Issue を閉じる。

## 守ること

- 画面の端末に出す行は、すべて `capture.sh` が sisakulint を走らせた出力にする。手で書いた出力を出さない。
- 例の workflow は、見せる変更の前後で sisakulint の出力が実際に変わることを、両方の版で走らせて確かめる。変わらない変更は選ばない。
- 例の workflow は、GitHub Actions の workflow として正しく動く形にする（たとえば、どの matrix の値でも真にならない `if` のように、例そのものが誤っている形を作らない）。
- 読み上げの文（`say`）は README の「読み上げの文」「英語の動画」に従う（日本語は英語の語をカタカナで、英語は `Sisakoolint` と綴る）。
- 声の名前とライセンスの表示を残す（README の「読み上げの声とライセンス」）。
- 選んだ変更ごとに、上流の PR と release notes の行を PR の本文に書く。
- PR は、code owner の approve を待ってから merge する。approve の後に push すると approve は外れるので、直したら approve を待ち直す。
