from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from m1_quantum_lab.algorithms import bell_state, ghz_state, grover_search, qft_basis_state

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "docs" / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

plt.style.use("dark_background")
BRAND = "#7dd3fc"
ACCENT = "#a78bfa"
GREEN = "#86efac"
PINK = "#f0abfc"


def save_prob_chart(state, title, filename, top=None):
    probs = state.probabilities()
    items = sorted(probs.items())
    if top:
        items = sorted(items, key=lambda kv: kv[1], reverse=True)[:top]
        items = sorted(items)
    labels = [k for k, _ in items]
    values = [v for _, v in items]
    fig, ax = plt.subplots(figsize=(12, 6), dpi=160)
    bars = ax.bar(labels, values, color=[BRAND if v == max(values) else ACCENT for v in values])
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("Probability")
    ax.set_xlabel("Computational basis state")
    ax.set_title(title, fontsize=18, fontweight="bold")
    ax.grid(axis="y", color="white", alpha=0.12)
    for bar, value in zip(bars, values):
        if value > 0.02:
            ax.text(bar.get_x() + bar.get_width() / 2, value + 0.025, f"{value:.1%}", ha="center", fontsize=10)
    fig.text(0.01, 0.01, "Quantum Mac Lab • classical state-vector quantum simulation for Apple Silicon and Intel Macs", color="#cbd5e1")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(ASSETS / filename, facecolor="#020617")
    plt.close(fig)


def save_dashboard():
    fig = plt.figure(figsize=(14, 8), dpi=160, facecolor="#020617")
    ax = fig.add_subplot(111)
    ax.axis("off")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.text(4, 92, "Quantum Mac Lab", fontsize=32, fontweight="bold", color="white")
    ax.text(4, 86, "Interactive quantum simulator for Apple Silicon and Intel Macs", fontsize=17, color="#cbd5e1")

    cards = [
        (4, 62, "Apple Silicon", "M1/M2/M3/M4 family\nARM64 NumPy wheels\nMetal-capable GPUs"),
        (36, 62, "Intel Mac", "CPU vector math path\nPortable NumPy backend\nSame circuit demos"),
        (68, 62, "Honest limit", "2^n memory growth\nRAM-sized qubit ceiling\nSimulator ≠ physical QPU"),
    ]
    for x, y, title, body in cards:
        rect = plt.Rectangle((x, y), 28, 21, facecolor="#0f172a", edgecolor="#38bdf8", linewidth=1.5)
        ax.add_patch(rect)
        ax.text(x + 2, y + 15, title, fontsize=17, fontweight="bold", color=BRAND)
        ax.text(x + 2, y + 5, body, fontsize=12.5, color="#e2e8f0", linespacing=1.4)

    x = np.arange(16)
    probs = grover_search(4, "1000").probabilities()
    values = [probs[format(i, "04b")] for i in x]
    chart = fig.add_axes([0.08, 0.12, 0.84, 0.32], facecolor="#020617")
    chart.bar([format(i, "04b") for i in x], values, color=[GREEN if format(i, "04b") == "1000" else PINK for i in x])
    chart.set_title("Grover search amplifies the marked state |1000>", color="white", fontsize=17)
    chart.set_ylim(0, 1)
    chart.tick_params(axis="x", labelrotation=45, colors="#cbd5e1")
    chart.tick_params(axis="y", colors="#cbd5e1")
    chart.grid(axis="y", alpha=0.12)
    for spine in chart.spines.values():
        spine.set_color("#334155")
    fig.savefig(ASSETS / "m1-quantum-lab-dashboard.png", facecolor="#020617", bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    save_prob_chart(bell_state(), "Bell state: entanglement gives only |00> and |11>", "bell-state-probabilities.png")
    save_prob_chart(ghz_state(4), "4-qubit GHZ state: all-zero/all-one correlation", "ghz-state-probabilities.png")
    save_prob_chart(grover_search(4, "1000"), "Grover search on 4 qubits: marked state amplification", "grover-search-amplification.png")
    save_prob_chart(qft_basis_state(3, 1), "Quantum Fourier Transform of |001>: phase-distributed amplitudes", "qft-probabilities.png")
    save_dashboard()
    print(f"Screenshots written to {ASSETS}")
