# Storyboard of the video "call-path".
# sub: the subtitle shown at the bottom. say: what the TTS reads (English words written in katakana).
# kind: "card" (full-screen card) or "split" (left terminal, right view). The page draws each id.
SCENES = [
    dict(id="intro", kind="card",
         sub="composite action の中の Finding に、呼び出しの経路が付くようになりました。3 つの段で見せます",
         say="コンポジットアクションの中のファインディングに、呼び出しの経路が付くようになりました。みっつの段で見せます。"),
    dict(id="files", kind="split",
         sub="a.yml と b.yml が、同じ composite action を呼びます。action は pull request のコードを checkout して、npm ci で実行します",
         say="エーヤムルとビーヤムルが、同じコンポジットアクションを呼びます。アクションは、プルリクエストのコードをチェックアウトして、エヌピーエム シーアイで実行します。"),
    dict(id="text", kind="split",
         sub="sisakulint を走らせると、Finding の下に call path が 2 本出ます。a.yml と b.yml の uses から辿った経路です",
         say="シサクリントを走らせると、ファインディングの下に、コールパスが二本出ます。エーヤムルとビーヤムルの、ユーゼスから辿った経路です。"),
    dict(id="json", kind="split",
         sub="同じ経路は、JSON では call_paths に入ります。SARIF では codeFlows に、経路の後に Evidence の場所が続きます",
         say="同じ経路は、ジェイソンでは、コールパスに入ります。サリフでは、コードフローズに、経路の後に、エビデンスの場所が続きます。"),
    dict(id="readall", kind="split",
         sub="--read-all で呼び出し元の a.yml だけを名指しても、action の中の Finding が出ます。action を呼ばない c.yml では何も出ません",
         say="リードオールで、呼び出し元のエーヤムルだけを名指しても、アクションの中のファインディングが出ます。アクションを呼ばない、シーヤムルでは、何も出ません。"),
    dict(id="outro", kind="card",
         sub="呼び出し元だけを変えた pull request でも、その経路の先の Finding が報告に入ります",
         say="呼び出し元だけを変えたプルリクエストでも、その経路の先のファインディングが、報告に入ります。"),
]


def load_data(fixture, out):
    """The data the page reads besides the timeline: fixture files and the captured transcripts."""
    import json
    rd = lambda p: p.read_text()
    return dict(
        files={"a.yml": rd(fixture / ".github/workflows/a.yml"),
               "b.yml": rd(fixture / ".github/workflows/b.yml"),
               "action.yml": rd(fixture / ".github/actions/build/action.yml")},
        text=rd(out / "text.txt"),
        jsontext=rd(out / "json.txt"),
        json=[json.loads(l) for l in rd(out / "json.jsonl").splitlines()],
        sarif=[json.loads(l) for l in rd(out / "sarif.jsonl").splitlines()],
        readall=rd(out / "readall.txt"),
    )
