"""Speech-line tests: two voices never talk at the same time.

Run:  python test_speech_queue.py
"""
import os
import sys
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import spelling_wheel_of_fortune as wof  # noqa: E402

passed = 0


def check(name, ok):
    global passed
    if not ok:
        raise AssertionError("FAIL: " + name)
    passed += 1
    print("ok - " + name)


# 1. Many voice lines asked for at once play one at a time, in order.
active = []
most_at_once = []
order = []
lock = threading.Lock()
done = threading.Event()


def _job(n):
    def run():
        with lock:
            active.append(n)
            most_at_once.append(len(active))
        time.sleep(0.05)
        with lock:
            active.remove(n)
            order.append(n)
            if len(order) == 6:
                done.set()
    return run


for n in range(6):
    wof._enqueue_speech(_job(n), ("test", n))
check("all six lines are spoken", done.wait(5))
check("never more than one voice at a time", max(most_at_once) == 1)
check("lines are spoken in the order asked", order == list(range(6)))

# 2. The same line already waiting is not queued twice.
gate = threading.Event()
spoken = []
wof._enqueue_speech(gate.wait, ("test", "hold"))
for _ in range(3):
    wof._enqueue_speech(lambda: spoken.append("board"), ("test", "board"))
finished = threading.Event()
wof._enqueue_speech(finished.set, ("test", "end"))
gate.set()
check("queue drains", finished.wait(5))
check("an identical waiting line is spoken once", spoken == ["board"])

# 3. Two Pat lines from two places never overlap: the Fish Audio
# path goes through the same speech line.
playing = []
peak = []
plock = threading.Lock()
both = threading.Event()
count = []


def fake_play(audio):
    with plock:
        playing.append(1)
        peak.append(len(playing))
    time.sleep(0.05)
    with plock:
        playing.pop()
        count.append(1)
        if len(count) == 2:
            both.set()
    return True


class _Resp:
    status = 200
    headers = {"Content-Type": "audio/mpeg"}

    def read(self):
        return b"ID3fake"

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class _Opener:
    def open(self, *a, **k):
        return _Resp()


orig_key = wof._load_fish_audio_key
orig_sound = wof.SOUND_AVAILABLE
orig_tts = wof._fish_audio_tts_bytes
wof._load_fish_audio_key = lambda: "test-key-not-real"
wof.SOUND_AVAILABLE = True
wof._fish_audio_tts_bytes = lambda text, key, ref, _opener=None: b"ID3fake"
try:
    a = wof._fish_speak("Pat line one", "pat-id", "Pat", _play=fake_play)
    b = wof._fish_speak("Pat line two", "pat-id", "Pat", _play=fake_play)
    check("both Pat lines start", a[0] and b[0])
    check("both Pat lines are spoken", both.wait(5))
    check("two Pat lines never play at the same time", max(peak) == 1)
finally:
    wof._load_fish_audio_key = orig_key
    wof.SOUND_AVAILABLE = orig_sound
    wof._fish_audio_tts_bytes = orig_tts

print(f"\n{passed} speech-line tests passed.")
