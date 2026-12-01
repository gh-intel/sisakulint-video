# Storyboard of the video "v0.4.4": what changed from v0.4.3.
# sub: the subtitle shown. say: what the TTS reads (English words written in katakana).
SCENES = [
    dict(id="intro", kind="card",
         sub="sisakulint v0.4.4 が出ました。主な変更を 3 つ見せます",
         say="シサクリント、バージョン、ゼロ、テン、ヨン、テン、ヨン、が出ました。主な変更を、みっつ見せます。"),
    dict(id="gitfetch", kind="split",
         sub="pull_request_target で、pull request の head の SHA を git fetch して git checkout し、npm ci を走らせる step を、v0.4.3 は見逃していました。v0.4.4 は untrusted-checkout の critical を出します",
         say="プルリクエストターゲットで、プルリクエストのヘッドのシャーを、ギットフェッチして、ギットチェックアウトし、エヌピーエムシーアイを走らせるステップを、ゼロテンヨンテンサンは見逃していました。ゼロテンヨンテンヨンは、アントラステッドチェックアウトの、クリティカルを出します。"),
    dict(id="refunknown", kind="split",
         sub="fetch する ref が script の出力で、読んだだけでは決まらないとき、v0.4.4 は untrusted-checkout を inconclusive として報告します",
         say="フェッチするレフが、スクリプトの出力で、読んだだけでは決まらないとき、ゼロテンヨンテンヨンは、アントラステッドチェックアウトを、インコンクルーシブとして報告します。"),
    dict(id="inherit", kind="split",
         sub="secrets: inherit で呼ぶ local の workflow を読んでいないとき、v0.4.3 は secrets-inherit.local と言い切っていました。v0.4.4 は inconclusive にして、その file を入力に足すよう言います",
         say="シークレッツインヘリットで呼ぶ、ローカルのワークフローを読んでいないとき、ゼロテンヨンテンサンは、シークレッツインヘリットのローカルと言い切っていました。ゼロテンヨンテンヨンは、インコンクルーシブにして、そのファイルを入力に足すよう言います。"),
    dict(id="outro", kind="card",
         sub="untrusted-checkout の新しい検出がひとつ、決まらない ref の inconclusive がひとつ、secrets-inherit の inconclusive がひとつ。ほかの変更は release notes にあります",
         say="アントラステッドチェックアウトの新しい検出がひとつ、決まらないレフのインコンクルーシブがひとつ、シークレッツインヘリットのインコンクルーシブがひとつ。ほかの変更は、リリースノートにあります。"),
]


def load_data(fixture, out):
    rd = lambda p: p.read_text()
    return dict(
        files={"build.yml": rd(fixture / "git-fetch/.github/workflows/build.yml"),
               "pick.yml": rd(fixture / "ref-unknown/.github/workflows/build.yml"),
               "release.yml": rd(fixture / "secrets-inherit/.github/workflows/release.yml")},
        gitfetch=rd(out / "git-fetch.txt"), refunknown=rd(out / "ref-unknown.txt"),
        inherit=rd(out / "secrets-inherit.txt"),
    )
