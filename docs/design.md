# Design: M1 Quantum Lab

## Product goal

Build the closest practical version of quantum computing that can run locally on a 2021 M1 iMac: a trustworthy, SEO-friendly, visual quantum circuit simulator for learning, demos, and GitHub discovery.

## Architecture

```mermaid
flowchart LR
  CLI[CLI demos] --> Algorithms[Algorithms: Bell, GHZ, Grover, QFT]
  Scripts[Screenshot generator] --> Algorithms
  Algorithms --> Engine[Dense state-vector engine]
  Engine --> NumPy[NumPy ARM64 vector operations]
  NumPy --> M1[Apple M1 CPU / unified memory]
  Hardware[Hardware inspector] --> CLI
  Tests[pytest suite] --> Engine
```

## Core engine

- `QuantumState(num_qubits)` allocates a `2^n` vector of `complex64` amplitudes.
- Qubit 0 is the least-significant bit for efficient bit masks.
- Basis labels are rendered big-endian for readability (`|1000>` style).
- Single-qubit gates update amplitude pairs in vectorized NumPy batches.
- CNOT swaps selected amplitude pairs using bit-mask indexing.
- Grover's diffuser is implemented as inversion around the mean.

## Why `complex64`

`complex128` is numerically stronger but halves the maximum state size. For educational circuits and visual demos, `complex64` is a better default on a 16 GB M1 iMac. Users can still instantiate `QuantumState(..., dtype=np.complex128)` in custom code if they prefer precision over reach.

## Files

- `src/m1_quantum_lab/simulator.py` — state-vector engine and gates.
- `src/m1_quantum_lab/algorithms.py` — Bell, GHZ, Grover, QFT, random demo.
- `src/m1_quantum_lab/hardware.py` — host inspection and qubit capacity math.
- `src/m1_quantum_lab/cli.py` — command-line demo runner.
- `scripts/generate_screenshots.py` — produces GitHub README screenshots.
- `docs/research.md` — research-backed rationale.
- `tests/test_simulator.py` — behavior tests.

## Future upgrades

1. Optional Metal/MPS backend through PyTorch or MLX for selected operations.
2. Tensor-network backend for low-entanglement circuits with more qubits.
3. Stabilizer backend for Clifford-only circuits at very high qubit counts.
4. Web UI with draggable gates and live probability plots.
5. Cloud quantum provider adapters for comparing simulation vs noisy real hardware.
