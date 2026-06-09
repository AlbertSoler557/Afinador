import numpy as np
import pyaudio

SAMPLE_RATE  = 44100
BUFFER_SIZE  = 4096
CHANNELS     = 1

INSTRUMENTS = {
    "guitarra": [
        ("E2", 82.41),
        ("A2", 110.00),
        ("D3", 146.83),
        ("G3", 196.00),
        ("B3", 246.94),
        ("E4", 329.63),
    ],
    "baix": [
        ("E1", 41.20),
        ("A1", 55.00),
        ("D2", 73.42),
        ("G2", 98.00),
    ],
}

CENTS_OK      = 8.0
MIN_AMPLITUDE = 0.05

FREQ_RANGES = {
    "guitarra": (70, 400),
    "baix":     (35, 130),
}


def hz_to_cents(f_detected, f_target):
    if f_detected <= 0:
        return 0.0
    return 1200 * np.log2(f_detected / f_target)


def find_closest_note(freq, notes):
    best  = min(notes, key=lambda n: abs(hz_to_cents(freq, n[1])))
    cents = hz_to_cents(freq, best[1])
    return best[0], best[1], cents


def refine_frequency(spectrum, freqs, peak_idx):
    """
    Interpolació parabòlica: troba el màxim real entre bins.
    Passa de resolució ~10 Hz a ~0.1 Hz sense necessitar més samples.
    """
    if peak_idx <= 0 or peak_idx >= len(spectrum) - 1:
        return freqs[peak_idx]
    a = spectrum[peak_idx - 1]
    b = spectrum[peak_idx]
    c = spectrum[peak_idx + 1]
    delta = 0.5 * (a - c) / (a - 2*b + c + 1e-10)
    bin_width = freqs[1] - freqs[0]
    return freqs[peak_idx] + delta * bin_width


def detect_pitch_hps(buffer, sr, fmin, fmax):
    windowed = buffer * np.hanning(len(buffer))
    spectrum = np.abs(np.fft.rfft(windowed))
    freqs    = np.fft.rfftfreq(len(buffer), d=1.0 / sr)

    hps = spectrum.copy()
    for h in range(2, 6):
        downsampled = spectrum[::h]
        hps[:len(downsampled)] *= downsampled

    # Màscara de rang
    mask = (freqs >= fmin) & (freqs <= fmax)
    hps  = hps * mask

    peak_idx = np.argmax(hps)

    # Interpolació per precisió sub-bin
    return refine_frequency(hps, freqs, peak_idx)


def build_bar(cents, width=20):
    clamped = max(-100, min(100, cents))
    center  = width // 2
    pos     = int(center + (clamped / 100) * center)
    pos     = max(0, min(width - 1, pos))
    bar     = ["-"] * width
    bar[center] = "|"
    bar[pos]    = "█"
    return "[" + "".join(bar) + "]"


def status_line(note_name, freq_detected, freq_target, cents):
    if abs(cents) <= CENTS_OK:
        status = "✓  AFINAT"
    elif cents > 0:
        status = f"↓  BAIXA  ({cents:+.1f} cents)"
    else:
        status = f"↑  PUJA   ({cents:+.1f} cents)"
    bar = build_bar(cents)
    return (
        f"  {note_name:<3}  {freq_detected:6.2f} Hz  "
        f"[obj {freq_target:.2f} Hz]  {bar}  {status}"
    )


def select_instrument():
    print("\n=== AFINADOR ===")
    print("  1. Guitarra")
    print("  2. Baix")
    while True:
        choice = input("\nTria instrument [1/2]: ").strip()
        if choice == "1":
            return "guitarra"
        elif choice == "2":
            return "baix"
        print("  Opció no vàlida.")


def main():
    instrument = select_instrument()
    notes      = INSTRUMENTS[instrument]
    fmin, fmax = FREQ_RANGES[instrument]

    print(f"\nInstrument: {instrument.upper()}")
    print("Prem Ctrl+C per sortir.\n")

    pa     = pyaudio.PyAudio()
    stream = pa.open(
        format=pyaudio.paFloat32,
        channels=CHANNELS,
        rate=SAMPLE_RATE,
        input=True,
        frames_per_buffer=BUFFER_SIZE,
    )

    # Acumula 8 chunks → 32768 samples → resolució ~1.3 Hz per bin
    accumulated = []
    history     = []

    try:
        while True:
            raw   = stream.read(BUFFER_SIZE, exception_on_overflow=False)
            chunk = np.frombuffer(raw, dtype=np.float32)

            if np.max(np.abs(chunk)) < MIN_AMPLITUDE:
                print("  [esperant senyal...]      ", end="\r")
                accumulated.clear()
                history.clear()
                continue

            accumulated.append(chunk)
            if len(accumulated) < 8:
                continue

            buffer = np.concatenate(accumulated)
            accumulated.clear()

            freq = detect_pitch_hps(buffer, SAMPLE_RATE, fmin, fmax)
            if freq <= 0:
                continue

            history.append(freq)
            if len(history) > 3:
                history.pop(0)
            freq_smooth = float(np.median(history))

            note_name, freq_target, cents = find_closest_note(freq_smooth, notes)
            line = status_line(note_name, freq_smooth, freq_target, cents)
            print(line + "   ", end="\r")

    except KeyboardInterrupt:
        print("\n\nAfinador aturat.")
    finally:
        stream.stop_stream()
        stream.close()
        pa.terminate()


if __name__ == "__main__":
    main()