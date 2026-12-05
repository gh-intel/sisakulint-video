# Storyboard of the video "v0.4.5": what changed from v0.4.4.
# sub: the subtitle shown. say: what the TTS reads (English words written in katakana).
SCENES = [
    dict(id="intro", kind="card",
         sub="sisakulint v0.4.5 が出ました。主な変更を 3 つ見せます",
         say="シサクリント、バージョン、ゼロ、テン、ヨン、テン、ゴ、が出ました。主な変更を、みっつ見せます。"),
    dict(id="disabled", kind="split",
         sub="--repo を渡し、GitHub が止めた workflow だと fact が言うとき、v0.4.5 はその workflow の Finding に workflow disabled と付けます。severity と exit code は変わりません",
         say="レポを渡し、ギットハブが止めたワークフローだと、ファクトが言うとき、ゼロテンヨンテンゴは、そのワークフローのファインディングに、ワークフローディセーブルドと付けます。セベリティと、イグジットコードは変わりません。"),
    dict(id="nevertrue", kind="split",
         sub="新しい quality rule の never-true-job-if は、workflow が走るどの event でも偽になる job の if を報告します。push だけで走る workflow の、release を待つ job です",
         say="新しいクオリティルールの、ネバートゥルージョブイフは、ワークフローが走るどのイベントでも偽になる、ジョブのイフを報告します。プッシュだけで走るワークフローの、リリースを待つジョブです。"),
    dict(id="digest", kind="split",
         sub="docker/build-push-action の出力 digest を run に書くと、v0.4.4 は critical の code-injection を inconclusive で出していました。v0.4.5 は出しません",
         say="ドッカーのビルドプッシュアクションの出力、ダイジェストを、ランに書くと、ゼロテンヨンテンヨンは、クリティカルのコードインジェクションを、インコンクルーシブで出していました。ゼロテンヨンテンゴは出しません。"),
    dict(id="outro", kind="card",
         sub="止められた workflow の印がひとつ、新しい quality rule がひとつ、code-injection の誤報の直しがひとつ。ほかの変更は release notes にあります",
         say="止められたワークフローの印がひとつ、新しいクオリティルールがひとつ、コードインジェクションの誤報の直しがひとつ。ほかの変更は、リリースノートにあります。"),
]


def load_data(fixture, out):
    rd = lambda p: p.read_text()
    return dict(
        files={"greet.yml": rd(fixture / "disabled/.github/workflows/greet.yml"),
               "release.yml": rd(fixture / "never-true/.github/workflows/release.yml"),
               "image.yml": rd(fixture / "build-digest/.github/workflows/image.yml")},
        disabled=rd(out / "disabled.txt"), nevertrue=rd(out / "never-true.txt"),
        digest=rd(out / "build-digest.txt"),
    )
