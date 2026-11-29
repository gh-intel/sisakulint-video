"""Reads a video's scenes.py, speaks each scene with Open JTalk, and writes
out/narration.wav and out/data.js (timeline + the video's data) for the page.

Usage: narrate.py <video dir> <fixture dir> <out dir>
"""
import importlib.util, json, pathlib, sys, wave

import numpy as np
import pyopenjtalk

LEAD, TAIL = 0.6, 1.0  # seconds of silence before and after each scene's narration
SR = 48000

video, fixture, out = (pathlib.Path(a).resolve() for a in sys.argv[1:4])
spec = importlib.util.spec_from_file_location("scenes", video / "scenes.py")
scenes = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scenes)

# The TTS of the video: scenes.TTS is ("openjtalk",) (the default, Japanese) or
# ("piper", <voice .onnx path relative to the repository>) (English).
tts = getattr(scenes, "TTS", ("openjtalk",))
if tts[0] == "piper":
    from piper import PiperVoice
    voice = PiperVoice.load(str(video.parent.parent / tts[1]))
    SR = voice.config.sample_rate

    def speak(text):
        chunks = list(voice.synthesize(text))
        return np.frombuffer(b"".join(c.audio_int16_bytes for c in chunks), np.int16), SR
else:
    def speak(text):
        x, sr = pyopenjtalk.tts(text)
        return np.clip(x, -32768, 32767).astype(np.int16), sr

audio, timeline, t = [], [], 0.0
for s in scenes.SCENES:
    x, sr = speak(s["say"])
    assert sr == SR, sr
    speech = len(x) / SR
    dur = LEAD + speech + TAIL
    audio += [np.zeros(int(LEAD * SR), np.int16), x, np.zeros(int(TAIL * SR), np.int16)]
    timeline.append(dict(id=s["id"], kind=s["kind"], sub=s["sub"], start=round(t, 3), dur=round(dur, 3)))
    t += dur

with wave.open(str(out / "narration.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(np.concatenate(audio).tobytes())

# sisakulint --version: "sisakulint <version>" then "commit <sha>" on the next line
lines = (out / "version.txt").read_text().splitlines()
version = lines[0].split()[-1]
commit = next((l.split()[1] for l in lines if l.startswith("commit ")), version)[:9]
data = dict(timeline=timeline, total=round(t, 3), version=version, commit=commit,
            **scenes.load_data(fixture, out))
(out / "data.js").write_text("window.DATA=" + json.dumps(data, ensure_ascii=False) + ";\n")
for s in timeline:
    print(f'{s["id"]:8} {s["start"]:7.2f}s +{s["dur"]:.2f}s')
print(f"total {t:.2f}s")
