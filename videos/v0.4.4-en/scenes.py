# Storyboard of the video "v0.4.4-en": the English version of "v0.4.4".
# sub: the subtitle shown. say: what the TTS reads.
TTS = ("piper", "voices/en_US-ljspeech-high.onnx")

SCENES = [
    dict(id="intro", kind="card",
         sub="sisakulint v0.4.4 is out. Here are three main changes.",
         say="Sisakoolint version zero point four point four is out. Here are three main changes."),
    dict(id="gitfetch", kind="split",
         sub="v0.4.3 missed a step on pull_request_target that fetches the head SHA of the pull request with git fetch, checks it out and runs npm ci. v0.4.4 reports a critical untrusted-checkout.",
         say="Version zero point four point three missed a step on pull request target that fetches the head SHA of the pull request with git fetch, checks it out, and runs npm C I. Version zero point four point four reports a critical untrusted checkout."),
    dict(id="refunknown", kind="split",
         sub="When the fetched ref is the output of a script and reading the workflow does not decide it, v0.4.4 reports untrusted-checkout as inconclusive.",
         say="When the fetched ref is the output of a script, and reading the workflow does not decide it, version zero point four point four reports untrusted checkout as inconclusive."),
    dict(id="inherit", kind="split",
         sub="When the local workflow called with secrets: inherit was not read, v0.4.3 reported secrets-inherit.local. v0.4.4 makes it inconclusive and asks to add the file to the inputs.",
         say="When the local workflow called with secrets inherit was not read, version zero point four point three reported secrets inherit local. Version zero point four point four makes it inconclusive, and asks to add the file to the inputs."),
    dict(id="outro", kind="card",
         sub="One new untrusted-checkout detection, one inconclusive for an unknown ref, one inconclusive for secrets-inherit. The release notes list the other changes.",
         say="One new untrusted checkout detection, one inconclusive for an unknown ref, and one inconclusive for secrets inherit. The release notes list the other changes."),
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
