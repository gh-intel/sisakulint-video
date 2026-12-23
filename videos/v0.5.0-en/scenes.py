# Storyboard of the video "v0.5.0-en": the English version of "v0.5.0".
# sub: the subtitle shown. say: what the TTS reads.
TTS = ("piper", "voices/en_US-ljspeech-high.onnx")

SCENES = [
    dict(id="intro", kind="card",
         sub="sisakulint v0.5.0 is out. Here are three main changes.",
         say="Sisakoolint version zero point five point zero is out. Here are three main changes."),
    dict(id="fixkind", kind="split",
         sub="--fix now takes the names of the fixes to write, and a Finding with a fix ends with the --fix value that writes it. The values safe and review are gone, and --fix without a value exits with 64.",
         say="The fix flag now takes the names of the fixes to write, and a finding with a fix ends with the value that writes it. The values safe and review are gone, and the fix flag without a value exits with sixty four."),
    dict(id="gate", kind="split",
         sub="--add-rule also runs a rule that does not run by default. When a quality rule named in --fail-on-quality reports something, 32 is added to the exit code.",
         say="The add rule flag also runs a rule that does not run by default. When a quality rule named in the fail on quality flag reports something, thirty two is added to the exit code."),
    dict(id="envarg", kind="split",
         sub="When a composite action copies an input to env and then passes it as a command argument, argument-injection now reports a critical Finding. v0.4.5 missed it.",
         say="When a composite action copies an input to an environment variable and then passes it as a command argument, argument injection now reports a critical finding. Version zero point four point five missed it."),
    dict(id="outro", kind="card",
         sub="New values for --fix, two flags that enforce quality rules in CI, one miss fixed in argument-injection. The release notes list the other changes.",
         say="New values for the fix flag, two flags that enforce quality rules in C I, and one miss fixed in argument injection. The release notes list the other changes."),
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
