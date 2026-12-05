# Storyboard of the video "v0.4.5-en": the English version of "v0.4.5".
# sub: the subtitle shown. say: what the TTS reads.
TTS = ("piper", "voices/en_US-ljspeech-high.onnx")

SCENES = [
    dict(id="intro", kind="card",
         sub="sisakulint v0.4.5 is out. Here are three main changes.",
         say="Sisakoolint version zero point four point five is out. Here are three main changes."),
    dict(id="disabled", kind="split",
         sub="With --repo, when a fact says that GitHub has disabled a workflow, v0.4.5 tags each Finding on that workflow with workflow disabled. The severity and the exit code do not change.",
         say="With the repo flag, when a fact says that GitHub has disabled a workflow, version zero point four point five tags each finding on that workflow with workflow disabled. The severity and the exit code do not change."),
    dict(id="nevertrue", kind="split",
         sub="The new quality rule never-true-job-if reports the if of a job that is false on every event the workflow runs on, such as a job waiting for release in a workflow that runs only on push.",
         say="The new quality rule, never true job if, reports the if of a job that is false on every event the workflow runs on, such as a job waiting for release in a workflow that runs only on push."),
    dict(id="digest", kind="split",
         sub="When the output digest of docker/build-push-action is written into a run script, v0.4.4 reported an inconclusive critical code-injection. v0.4.5 does not.",
         say="When the output digest of docker build push action is written into a run script, version zero point four point four reported an inconclusive critical code injection. Version zero point four point five does not."),
    dict(id="outro", kind="card",
         sub="One tag for disabled workflows, one new quality rule, one false positive fixed in code-injection. The release notes list the other changes.",
         say="One tag for disabled workflows, one new quality rule, and one false positive fixed in code injection. The release notes list the other changes."),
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
