# Storyboard of the video "v0.4.3": what changed from v0.4.2.
# sub: the subtitle shown. say: what the TTS reads (English words written in katakana).
SCENES = [
    dict(id="intro", kind="card",
         sub="sisakulint v0.4.3 が出ました。主な変更を 3 つ見せます",
         say="シサクリント、バージョン、ゼロ、テン、ヨン、テン、サン、が出ました。主な変更を、みっつ見せます。"),
    dict(id="privatekey", kind="split",
         sub="新しい quality rule の private-key-in-secrets は、secret に置いた GitHub App や SSH の秘密鍵を step に渡す所を報告します。--rule で名指したときに走ります",
         say="新しいクオリティルールの、プライベートキーインシークレッツは、シークレットに置いた、ギットハブアップや、エスエスエイチの秘密鍵を、ステップに渡す所を報告します。ルールオプションで名指したときに走ります。"),
    dict(id="unmasked", kind="split",
         sub="(github.head_ref || env).DB のように、式を通して env の secret を取り出す形を、v0.4.2 は見逃していました。v0.4.3 は unmasked-secret-exposure の Finding を出します",
         say="ギットハブヘッドレフ、または、エンヴの、ディービーのように、式を通して、エンヴのシークレットを取り出す形を、ゼロテンヨンテンニは見逃していました。ゼロテンヨンテンサンは、アンマスクトシークレットエクスポージャーのファインディングを出します。"),
    dict(id="envguard", kind="split",
         sub="正規表現で数字だけと確かめてから $GITHUB_ENV に書く step を、v0.4.2 は envvar-injection の critical と報告していました。v0.4.3 は報告しません",
         say="正規表現で、数字だけと確かめてから、ギットハブエンヴに書くステップを、ゼロテンヨンテンニは、エンヴヴァーインジェクションの、クリティカルと報告していました。ゼロテンヨンテンサンは報告しません。"),
    dict(id="outro", kind="card",
         sub="新しい rule がひとつ、見逃しの直しがひとつ、誤報の直しがひとつ。ほかの変更は release notes にあります",
         say="新しいルールがひとつ、見逃しの直しがひとつ、誤報の直しがひとつ。ほかの変更は、リリースノートにあります。"),
]


def load_data(fixture, out):
    rd = lambda p: p.read_text()
    return dict(
        files={"release.yml": rd(fixture / "private-key/.github/workflows/release.yml"),
               "migrate.yml": rd(fixture / "unmasked/.github/workflows/migrate.yml"),
               "issue.yml": rd(fixture / "env-guard/.github/workflows/issue.yml")},
        privatekey=rd(out / "private-key.txt"), unmasked=rd(out / "unmasked.txt"),
        envguard=rd(out / "env-guard.txt"),
    )
