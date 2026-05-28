# Design: Quantum Mac Lab

## Product goal

Build the closest practical version of quantum computing that can run locally on common Macs: a trustworthy, SEO-friendly, visual quantum circuit simulator for learning, demos, and GitHub discovery.

The project started as **M1 Quantum Lab**, but the design is now broader: **Quantum Mac Lab** supports Apple Silicon Macs, Intel Macs, and portable Python hosts. The repo name remains `m1-quantum-lab` for continuity.

## Architecture

```mermaid
flowchart LR
  UI[Sci-fi web UI] --> JS[Browser state-vector simulator]
  CLI[CLI demos] --> Algorithms[Python algorithms: Bell, GHZ, Grover, QFT]
  Scripts[Screenshot generator] --> Algorithms
  Algorithms --> Engine[Dense state-vector engine]
  Engine --> NumPy[NumPy vector operations]
  NumPy --> Host[Apple Silicon / Intel Mac / portable host]
  Hardware[Generic host classifier] --> CLI
  Tests[pytest suite] --> Engine
  Tests --> Hardware
  Tests --> UI
```

## Interactive UI

`web/index.html` is a self-contained HTML/CSS/JavaScript cockpit with no build step. It includes:

- Animated Bloch/amplitude-field canvas.
- Preset algorithm buttons: Bell, GHZ, Grover, QFT.
- Qubit-count slider.
- Gate controls: H layer, X, Z, CNOT.
- Circuit-wire visualization.
- Probability-collapse bars.
- Telemetry terminal.
- Mac compatibility selector and RAM capacity estimator.

Visual style combines xAI/Linear-style technical darkness with sci-fi neon quantum graphics: dark star grid, cyan/violet/magenta glow, monospace cockpit labels, translucent panels, and animated amplitude particles.

## Core Python engine

- `QuantumState(num_qubits)` allocates a `2^n` vector of `complex64` amplitudes.
- Qubit 0 is the least-significant bit for efficient bit masks.
- Basis labels are rendered big-endian for readability (`|1000>` style).
- Single-qubit gates update amplitude pairs in vectorized NumPy batches.
- CNOT swaps selected amplitude pairs using bit-mask indexing.
- Grover's diffuser is implemented as inversion around the mean.

## Hardware generalization

`src/m1_quantum_lab/hardware.py` now separates:

- `estimate_state_vector_capacity(...)` — pure memory math, not Apple-specific.
- `classify_host(...)` — classifies Apple Silicon Mac, Intel Mac, Mac/unknown, or portable Python host.
- `inspect_host()` — reads local system details and returns non-sensitive simulator sizing metadata.

## Why `complex64`

`complex128` is numerically stronger but halves the maximum state size. For educational circuits and visual demos, `complex64` is a better default on typical consumer Macs. Users can still instantiate `QuantumState(..., dtype=np.complex128)` in custom code if they prefer precision over reach.

## Files

- `web/index.html` — interactive sci-fi quantum simulator UI.
- `src/m1_quantum_lab/simulator.py` — state-vector engine and gates.
- `src/m1_quantum_lab/algorithms.py` — Bell, GHZ, Grover, QFT, random demo.
- `src/m1_quantum_lab/hardware.py` — host inspection, classification, and qubit capacity math.
- `src/m1_quantum_lab/cli.py` — command-line demo runner.
- `scripts/generate_screenshots.py` — produces static GitHub README screenshots.
- `docs/research.md` — research-backed rationale.
- `tests/` — behavior tests for simulator, hardware, and web UI.

## Future upgrades

1. Optional Metal/MPS backend through PyTorch or MLX for selected operations.
2. Tensor-network backend for low-entanglement circuits with more qubits.
3. Stabilizer backend for Clifford-only circuits at very high qubit counts.
4. Drag/drop circuit editor with exportable JSON circuits.
5. Cloud quantum provider adapters for comparing simulation vs noisy real hardware.
