# Storyboard of the video "v0.4.3-en": the English version of "v0.4.3".
# sub: the subtitle shown. say: what the TTS reads.
TTS = ("piper", "voices/en_US-ljspeech-high.onnx")

SCENES = [
    dict(id="intro", kind="card",
         sub="sisakulint v0.4.3 is out. Here are three main changes.",
         say="Sisakoolint version zero point four point three is out. Here are three main changes."),
    dict(id="privatekey", kind="split",
         sub="The new quality rule private-key-in-secrets reports a step that gets the private key of a GitHub App or an SSH key from a secret. It runs when --rule names it.",
         say="The new quality rule, private key in secrets, reports a step that gets the private key of a GitHub App or an SSH key from a secret. It runs when the rule option names it."),
    dict(id="unmasked", kind="split",
         sub="v0.4.2 missed a secret of env taken out through an expression like (github.head_ref || env).DB. v0.4.3 reports it as unmasked-secret-exposure.",
         say="Version zero point four point two missed a secret of env taken out through an expression like github head ref or env, dot D B. Version zero point four point three reports it as unmasked secret exposure."),
    dict(id="envguard", kind="split",
         sub="v0.4.2 reported a critical envvar-injection for a step that checks the value is digits with a regular expression before writing $GITHUB_ENV. v0.4.3 does not.",
         say="Version zero point four point two reported a critical envvar injection for a step that checks the value is digits with a regular expression before writing GitHub env. Version zero point four point three does not."),
    dict(id="outro", kind="card",
         sub="One new rule, one missed finding fixed, one false positive fixed. The release notes list the other changes.",
         say="One new rule, one missed finding fixed, and one false positive fixed. The release notes list the other changes."),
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
