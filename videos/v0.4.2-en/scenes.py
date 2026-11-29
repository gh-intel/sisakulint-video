# Storyboard of the video "v0.4.2-en": the English version of "v0.4.2".
# sub: the subtitle shown. say: what the TTS reads.
TTS = ("piper", "voices/en_US-ljspeech-high.onnx")

SCENES = [
    dict(id="intro", kind="card",
         sub="sisakulint v0.4.2 is out. Here are two main changes.",
         say="Sisakoolint version zero point four point two is out. Here are two main changes."),
    dict(id="text", kind="split",
         sub="A Finding in a composite action now carries its call paths. a.yml and b.yml both call the action, so there are two.",
         say="A Finding in a composite action now carries its call paths. A dot yml and b dot yml both call the action, so there are two."),
    dict(id="readall", kind="split",
         sub="With --read-all, naming only the caller a.yml still reports the Finding in the action.",
         say="With read all, naming only the caller, a dot yml, still reports the Finding in the action."),
    dict(id="selfhosted", kind="split",
         sub="When two matrix combinations give the same self-hosted label, v0.4.1 stopped with a rule error. v0.4.2 reports the Findings without an error.",
         say="When two matrix combinations give the same self hosted label, version zero point four point one stopped with a rule error. Version zero point four point two reports the Findings without an error."),
    dict(id="outro", kind="card",
         sub="Also: artifact-poisoning reads more uploads, uses that leave the repository are checked, pull_request_review jobs are covered, and an if that is never true reads as false.",
         say="Also, artifact poisoning reads more uploads, uses that leave the repository are checked, pull request review jobs are covered, and an if that can never be true now reads as false."),
]


def load_data(fixture, out):
    rd = lambda p: p.read_text()
    cp = fixture / "call-path/.github"
    return dict(
        files={"a.yml": rd(cp / "workflows/a.yml"), "b.yml": rd(cp / "workflows/b.yml"),
               "action.yml": rd(cp / "actions/build/action.yml"),
               "sh.yml": rd(fixture / "self-hosted/.github/workflows/w.yml")},
        text=rd(out / "text.txt"), readall=rd(out / "readall.txt"),
        selfhosted=rd(out / "self-hosted.txt"),
    )
