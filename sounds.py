"""Lightweight beep sounds for the timer — pure Python + paplay, no extra deps."""
import io
import math
import struct
import subprocess
import threading
import wave

SAMPLE_RATE = 44100


def _sine(frequency, duration, volume=0.25):
    n = int(SAMPLE_RATE * duration)
    frames = []
    for i in range(n):
        t = i / SAMPLE_RATE
        # Short linear attack/release to avoid clicks
        env = min(t * 80, 1.0, (duration - t) * 80)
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
                ["paplay", "--raw", f"--rate={SAMPLE_RATE}", "--channels=1", "--format=s16le"],
                stdin=subprocess.PIPE,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            # paplay --raw expects raw PCM, not WAV — strip the 44-byte header
            proc.communicate(wav_bytes[44:])
        except Exception:
            pass
    threading.Thread(target=_run, daemon=True).start()


# Pre-baked sounds
# Countdown tick: short sharp high beep — signals "get ready"
_TICK = _wav((1100, 0.07))

# Phase complete: soft low thud — "that one's done"
_PHASE_DONE = _wav((500, 0.10), (0, 0.04), (500, 0.10))

# All done: short ascending triple — "finished"
_ALL_DONE = _wav((600, 0.10), (0, 0.03), (800, 0.10), (0, 0.03), (1050, 0.18))


def play_tick():
    """Short high beep — used for 3-2-1 countdown."""
    _play(_TICK)


def play_phase_done():
    """Double low thud — a work phase just finished."""
    _play(_PHASE_DONE)


def play_all_done():
    """Ascending triple — the whole exercise is complete."""
    _play(_ALL_DONE)
