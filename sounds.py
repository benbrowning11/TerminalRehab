"""Lightweight beep sounds for the timer — pure Python + paplay, no extra deps."""
import io
import math
import struct
import subprocess
import threading
import wave

SAMPLE_RATE = 44100
ATTACK  = 0.008   # 8 ms ramp up
RELEASE = 0.025   # 25 ms ramp down — longer tail feels less abrupt


def _sine(frequency, duration, volume=0.28):
    n = int(SAMPLE_RATE * duration)
    attack_n  = int(SAMPLE_RATE * ATTACK)
    release_n = int(SAMPLE_RATE * RELEASE)
    frames = []
    for i in range(n):
        if i < attack_n:
            env = i / attack_n
        elif i >= n - release_n:
            env = (n - i) / release_n
        else:
            env = 1.0
        t = i / SAMPLE_RATE
        sample = int(32767 * volume * env * math.sin(2 * math.pi * frequency * t))
        frames.append(struct.pack("<h", max(-32768, min(32767, sample))))
    return b"".join(frames)


def _silence(duration):
    return b"\x00\x00" * int(SAMPLE_RATE * duration)


def _wav(*segments):
    """Build a WAV from [(freq, dur), ...] where freq=0 → silence."""
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SAMPLE_RATE)
        for freq, dur in segments:
            w.writeframes(_silence(dur) if freq == 0 else _sine(freq, dur))
    return buf.getvalue()


def _play(wav_bytes):
    def _run():
        try:
            proc = subprocess.Popen(
                ["paplay", "/dev/stdin"],
                stdin=subprocess.PIPE,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            proc.communicate(wav_bytes)
        except Exception:
            pass
    threading.Thread(target=_run, daemon=True).start()


# Pre-baked sounds — musical notes (A4=440, C5=523, E5=659, G5=784)

# Countdown tick: short A5 — clear and distinct, not harsh
_TICK = _wav((880, 0.07))

# Phase done: double E5 — "set done, rest incoming"
_PHASE_DONE = _wav((659, 0.13), (0, 0.07), (659, 0.13))

# All done: C major arpeggio (C5 → E5 → G5) — satisfying finish
_ALL_DONE = _wav((523, 0.11), (0, 0.04), (659, 0.11), (0, 0.04), (784, 0.18))


def play_tick():
    """Short A5 beep — 3-2-1 countdown."""
    _play(_TICK)


def play_phase_done():
    """Soft E5 tone — a work phase just finished."""
    _play(_PHASE_DONE)


def play_all_done():
    """C major arpeggio — the whole exercise is complete."""
    _play(_ALL_DONE)
