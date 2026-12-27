"""Erzeugt alle Spielgeräusche rechnerisch, ohne fremde Aufnahmen.

pip install numpy scipy lameenc
python tools/sound/render.py
"""
from pathlib import Path

import lameenc
import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

SR = 44100
OUT = Path(__file__).resolve().parents[2] / "web/public/sound"
rng = np.random.default_rng(7)


def t(seconds):
    return np.arange(int(seconds * SR)) / SR


def noise(seconds):
    return rng.standard_normal(int(seconds * SR))


def band(x, low=None, high=None, order=2):
    if low and high:
        sos = butter(order, [low, high], "band", fs=SR, output="sos")
    elif low:
        sos = butter(order, low, "high", fs=SR, output="sos")
    else:
        sos = butter(order, high, "low", fs=SR, output="sos")
    return sosfilt(sos, x)


def decay(seconds, tau, attack=0.0008):
    x = t(seconds)
    return np.minimum(1, x / attack) * np.exp(-x / tau)


def sweep(seconds, start, end, tau):
    """Ton, der von start auf end abfällt."""
    f = end + (start - end) * np.exp(-t(seconds) / tau)
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def mix(length, *parts):
    out = np.zeros(int(length * SR))
    for at, x in parts:
        i = int(at * SR)
        x = x[: max(0, len(out) - i)]
        out[i : i + len(x)] += x
    return out


def outdoors(x, seconds, amount, high=2500):
    """Kurzer Nachhall wie im offenen Gelände."""
    tail = band(noise(seconds), 120, high) * np.exp(-t(seconds) / (seconds / 4))
    tail /= np.sqrt(np.sum(tail**2))
    wet = fftconvolve(x, tail)[: len(x)]
    return x + amount * wet


def unit(x):
    return x / np.max(np.abs(x))


def rifle():
    def round_():
        crack = unit(band(noise(0.09), 1100, 7500)) * decay(0.09, 0.011)
        body = unit(band(noise(0.12), 180, 900)) * decay(0.12, 0.022)
        return mix(0.12, (0, crack), (0, 0.8 * body), (0, 0.5 * sweep(0.12, 210, 90, 0.02) * decay(0.12, 0.025)))

    x = mix(0.62, (0, round_()), (0.095, 0.85 * round_()), (0.19, 0.9 * round_()))
    return outdoors(x, 0.35, 0.35)


def cannon():
    crack = unit(band(noise(0.2), 500, 5000)) * decay(0.2, 0.018)
    boom = sweep(0.9, 150, 48, 0.05) * decay(0.9, 0.17)
    air = unit(band(noise(0.9), None, 420)) * decay(0.9, 0.15)
    return outdoors(np.tanh(1.6 * mix(1.1, (0, crack), (0, 1.2 * boom), (0, air))), 0.8, 0.4, 1200)


def howitzer():
    thump = sweep(1.3, 110, 36, 0.07) * decay(1.3, 0.28)
    air = unit(band(noise(1.3), None, 260)) * decay(1.3, 0.24)
    crack = unit(band(noise(0.2), 300, 2600)) * decay(0.2, 0.03)
    return outdoors(np.tanh(1.7 * mix(1.6, (0, 1.3 * thump), (0, air), (0, 0.6 * crack))), 1.2, 0.5, 800)


def rocket():
    x = t(0.75)
    hiss = unit(band(noise(0.75), 700, 6500)) * np.minimum(1, x / 0.02) * np.exp(-x / 0.2)
    rush = unit(band(noise(0.75), 150, 700)) * np.minimum(1, x / 0.03) * np.exp(-x / 0.24)
    pop = sweep(0.2, 260, 70, 0.02) * decay(0.2, 0.035)
    return outdoors(mix(0.95, (0, pop), (0.02, 0.7 * hiss), (0.02, 0.9 * rush)), 0.4, 0.25)


def impact():
    ring = sum(a * np.sin(2 * np.pi * f * t(0.4)) * decay(0.4, d)
               for f, a, d in ((640, 1, 0.05), (1130, 0.7, 0.04), (1790, 0.5, 0.03), (2710, 0.3, 0.02)))
    dirt = unit(band(noise(0.4), 250, 3200)) * decay(0.4, 0.035)
    return mix(0.45, (0, 0.35 * ring), (0, dirt), (0, 0.7 * sweep(0.3, 180, 70, 0.03) * decay(0.3, 0.05)))


def blast(length, low, tau, debris):
    boom = sweep(length, low * 2.6, low, 0.09) * decay(length, tau)
    body = unit(band(noise(length), None, 700)) * decay(length, tau * 0.8, 0.004)
    crack = unit(band(noise(0.3), 600, 6000)) * decay(0.3, 0.03)
    bits = [(rng.uniform(0.15, length * 0.7), rng.uniform(0.05, 0.2) * unit(band(noise(0.06), 900, 5000)) * decay(0.06, 0.01))
            for _ in range(debris)]
    x = np.tanh(1.8 * mix(length, (0, 1.2 * boom), (0, 1.1 * body), (0, 0.8 * crack)))
    return outdoors(x + mix(length, *bits), 1.0, 0.4, 1400)


def tone(notes, length, gap, partials=(1, 0.35, 0.12), tau=0.16):
    parts = []
    for i, f in enumerate(notes):
        s = sum(a * np.sin(2 * np.pi * f * (n + 1) * t(tau * 5)) for n, a in enumerate(partials))
        parts.append((i * gap, s * decay(tau * 5, tau, 0.006)))
    return mix(length, *parts)


def alarm():
    x = t(0.9)
    f = np.where((x % 0.3) < 0.15, 620, 470)
    s = np.tanh(2 * np.sin(2 * np.pi * np.cumsum(f) / SR))
    return band(s, None, 2200) * np.minimum(1, x / 0.01) * np.minimum(1, (0.9 - x) / 0.05)


LOOP = 2.0


def engine():
    """Exakt periodisch über LOOP Sekunden. Der Spieler wiederholt nur das Mittelstück."""
    n = int(LOOP * SR)
    x = np.arange(n) / SR
    s = sum(a * np.sin(2 * np.pi * f * x + p) for f, a, p in
            ((38, 1, 0), (57, 0.7, 1), (76, 0.8, 2), (114, 0.5, 0.5), (152, 0.35, 1.7), (228, 0.2, 2.2)))
    s = s * (0.75 + 0.25 * np.sin(2 * np.pi * 19 * x))
    spectrum = np.fft.rfft(rng.standard_normal(n))
    freqs = np.fft.rfftfreq(n, 1 / SR)
    spectrum *= np.exp(-(((freqs - 260) / 190) ** 2))
    rattle = unit(np.fft.irfft(spectrum, n)) * (0.55 + 0.45 * np.sin(2 * np.pi * 9.5 * x))
    s = np.tanh(0.6 * s + 1.1 * rattle)
    return np.concatenate([s, s[: int(0.3 * SR)]])


SOUNDS = {
    "rifle": (rifle, 0.7), "cannon": (cannon, 0.9), "howitzer": (howitzer, 0.95), "rocket": (rocket, 0.75),
    "impact": (impact, 0.7), "explosion": (lambda: blast(1.6, 42, 0.3, 14), 0.95),
    "collapse": (lambda: blast(2.8, 34, 0.6, 40), 0.95),
    "order": (lambda: tone((523, 784), 0.4, 0.07, tau=0.05), 0.5),
    "denied": (lambda: tone((196, 165), 0.5, 0.11, (1, 0.6, 0.4, 0.25), 0.06), 0.5),
    "ready": (lambda: tone((587, 740, 880), 0.9, 0.09, tau=0.1), 0.5),
    "alarm": (alarm, 0.5),
    "hill-won": (lambda: tone((392, 523, 659), 1.1, 0.12, (1, 0.5, 0.3, 0.15), 0.14), 0.6),
    "hill-lost": (lambda: tone((392, 330, 262), 1.1, 0.14, (1, 0.5, 0.3, 0.15), 0.14), 0.6),
    "victory": (lambda: tone((392, 523, 659, 784, 1047), 2.4, 0.17, (1, 0.5, 0.35, 0.2), 0.32), 0.7),
    "defeat": (lambda: tone((330, 294, 262, 196), 2.4, 0.28, (1, 0.5, 0.35, 0.2), 0.32), 0.7),
    "engine": (engine, 0.6),
}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, (make, peak) in SOUNDS.items():
        x = make()
        if name != "engine":
            x = band(x, 28)
            fade = int(0.03 * SR)
            x[-fade:] *= np.linspace(1, 0, fade)
        x = unit(x) * peak
        encoder = lameenc.Encoder()
        encoder.set_bit_rate(80)
        encoder.set_in_sample_rate(SR)
        encoder.set_channels(1)
        encoder.set_quality(2)
        encoder.silence()
        data = encoder.encode((x * 32767).astype("<i2").tobytes()) + encoder.flush()
        (OUT / f"{name}.mp3").write_bytes(data)
        print(f"{name:10} {len(x)/SR:4.2f} s {len(data)//1024:3} KB  Lautheit {20*np.log10(np.sqrt(np.mean(x**2))):.0f} dB")


if __name__ == "__main__":
    main()
