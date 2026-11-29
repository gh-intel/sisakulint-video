# Storyboard of the video "v0.4.2": what changed from v0.4.1.
# sub: the subtitle shown. say: what the TTS reads (English words written in katakana).
SCENES = [
    dict(id="intro", kind="card",
         sub="sisakulint v0.4.2 が出ました。主な変更を 3 つ見せます",
         say="シサクリント、バージョン、ゼロ、テン、ヨン、テン、ニ、が出ました。主な変更を、みっつ見せます。"),
    dict(id="text", kind="split",
         sub="composite action の中の Finding に、呼び出しの経路（call path）が付きます。a.yml と b.yml から呼ばれているので 2 本です",
         say="コンポジットアクションの中のファインディングに、呼び出しの経路、コールパスが付きます。エーヤムルとビーヤムルから呼ばれているので、二本です。"),
    dict(id="readall", kind="split",
         sub="--read-all で呼び出し元の a.yml だけを名指しても、action の中の Finding が出ます",
         say="リードオールで、呼び出し元のエーヤムルだけを名指しても、アクションの中のファインディングが出ます。"),
    dict(id="ifmatrix", kind="split",
         sub="matrix に windows が無いので、この step は決して走りません。v0.4.1 は Finding を出していましたが、v0.4.2 は出しません",
         say="マトリックスにウィンドウズが無いので、このステップは、決して走りません。ゼロテンヨンテンイチは、ファインディングを出していましたが、ゼロテンヨンテンニは、出しません。"),
    dict(id="selfhosted", kind="split",
         sub="matrix の 2 つの組み合わせが同じ self-hosted のラベルを持つと、v0.4.1 は rule のエラーで終わりました。v0.4.2 はエラーにならず、Finding を出します",
         say="マトリックスのふたつの組み合わせが、同じセルフホステッドのラベルを持つと、ゼロテンヨンテンイチは、ルールのエラーで終わりました。ゼロテンヨンテンニは、エラーにならず、ファインディングを出します。"),
    dict(id="outro", kind="card",
         sub="ほかにも、artifact-poisoning が読む upload が増え、repository の外に出る uses も調べ、pull_request_review の job も扱うようになりました",
         say="ほかにも、アーティファクトポイズニングが読むアップロードが増え、リポジトリの外に出るユーゼスも調べ、プルリクエストレビューのジョブも、扱うようになりました。"),
]


def load_data(fixture, out):
    rd = lambda p: p.read_text()
    cp = fixture / "call-path/.github"
    return dict(
        files={"a.yml": rd(cp / "workflows/a.yml"), "b.yml": rd(cp / "workflows/b.yml"),
               "action.yml": rd(cp / "actions/build/action.yml"),
               "if.yml": rd(fixture / "if-matrix/.github/workflows/w.yml"),
               "sh.yml": rd(fixture / "self-hosted/.github/workflows/w.yml")},
        text=rd(out / "text.txt"), readall=rd(out / "readall.txt"),
        ifmatrix=rd(out / "if-matrix.txt"), selfhosted=rd(out / "self-hosted.txt"),
    )
