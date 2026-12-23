# Storyboard of the video "v0.5.0": what changed from v0.4.5.
# sub: the subtitle shown. say: what the TTS reads (English words written in katakana).
SCENES = [
    dict(id="intro", kind="card",
         sub="sisakulint v0.5.0 が出ました。主な変更を 3 つ見せます",
         say="シサクリント、バージョン、ゼロ、テン、ゴ、テン、ゼロ、が出ました。主な変更を、みっつ見せます。"),
    dict(id="fixkind", kind="split",
         sub="--fix は、書く直しを名前で選ぶ形に変わりました。直しのある Finding の末尾に、それを書く --fix の値が出ます。safe と review は無くなり、値の無い --fix は exit 64 です",
         say="フィックスは、書く直しを名前で選ぶ形に変わりました。直しのあるファインディングの末尾に、それを書く、フィックスの値が出ます。セーフと、レビューは無くなり、値の無いフィックスは、イグジットコード、ろくじゅうよんです。"),
    dict(id="gate", kind="split",
         sub="--add-rule は、既定で走らない rule を足して走らせます。--fail-on-quality に挙げた quality rule が何かを報告すると、exit code に 32 が足されます",
         say="アドルールは、既定で走らないルールを、足して走らせます。フェイルオンクオリティに挙げたクオリティルールが、何かを報告すると、イグジットコードに、さんじゅうにが足されます。"),
    dict(id="envarg", kind="split",
         sub="composite action の input を env に移してからコマンドの引数に渡す形を、argument-injection が critical で報告します。v0.4.5 は見逃していました",
         say="コンポジットアクションのインプットを、エンブに移してから、コマンドの引数に渡す形を、アーギュメントインジェクションが、クリティカルで報告します。ゼロテンヨンテンゴは、見逃していました。"),
    dict(id="outro", kind="card",
         sub="--fix の値の変更、quality rule を CI で守らせる flag、argument-injection の見逃しの直し。ほかの変更は release notes にあります",
         say="フィックスの値の変更、クオリティルールをシーアイで守らせるフラグ、アーギュメントインジェクションの見逃しの直し。ほかの変更は、リリースノートにあります。"),
]


def load_data(fixture, out):
    rd = lambda p: p.read_text()
    return dict(
        files={"title.yml": rd(fixture / "fix-kind/.github/workflows/title.yml"),
               "test.yml": rd(fixture / "quality-gate/.github/workflows/test.yml"),
               "note.yml": rd(fixture / "env-argument/.github/workflows/note.yml"),
               "action.yml": rd(fixture / "env-argument/.github/actions/unpack-note/action.yml")},
        fixkind=rd(out / "fix-kind.txt"), gate=rd(out / "quality-gate.txt"),
        envarg=rd(out / "env-argument.txt"),
    )
