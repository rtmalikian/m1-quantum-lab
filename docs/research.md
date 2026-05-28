# Research Notes: What is the closest thing to quantum computing on an M1 iMac?

## Executive answer

A 2021 M1 iMac cannot become a physical quantum computer: it has classical ARM CPU cores, an Apple GPU, unified DRAM, and no controllable qubits, dilution refrigerator, photonic/ion-trap hardware, or quantum measurement stack. The closest faithful implementation is therefore a **classical quantum circuit simulator**: store a vector of complex probability amplitudes and apply unitary gate matrices exactly enough for educational algorithms.

For this machine, the best default is a **dense state-vector simulator using `complex64` NumPy arrays**. On Apple Silicon, NumPy wheels use optimized ARM64 vector math and can benefit from Apple's Accelerate/vecLib stack. The design maps well to the M1's 8 CPU cores, fast memory subsystem, and 16 GB unified memory while avoiding heavyweight dependencies.

## Approaches compared

| Approach | What it simulates | Strength | Weakness | Fit for 16 GB M1 iMac |
|---|---|---:|---:|---|
| Dense state vector | Exact pure-state amplitudes over `2^n` basis states | Simple, transparent, supports universal gates | Memory doubles per qubit | Best general-purpose educational fit up to low/mid 20s comfortably; ~30 qubits only with care |
| Tensor networks / MPS | Circuits with limited entanglement | Can reach more qubits when entanglement is low | More complex; poor for high-entanglement circuits | Future extension, not the MVP |
| Stabilizer simulation | Clifford circuits only | Thousands of qubits possible | Cannot simulate universal algorithms like Grover/Shor without approximation | Useful extension for Clifford demos |
| Quantum annealing emulator | Optimization dynamics | Good for Ising/QUBO intuition | Not universal gate-model QC | Out of scope for this release |
| Cloud quantum hardware | Real qubits via IBM/AWS/etc. | Actual noisy QPUs | Requires accounts/network; limited access | Good optional integration later |

## Why dense state-vector first

A gate-model quantum computer with `n` ideal qubits is described by a complex vector with `2^n` amplitudes. A one-qubit gate updates pairs of amplitudes; a controlled gate swaps or phases selected amplitude pairs. These operations are vectorizable array transforms, so the M1 can run them efficiently in native ARM64 NumPy.

Memory is the real limit:

- `complex64`: 8 bytes/amplitude.
- `complex128`: 16 bytes/amplitude.
- `n` qubits require `2^n * bytes_per_amplitude` bytes before overhead.

On the detected 2021 iMac:

- Apple M1, ARM64.
- 8 CPU cores.
- 16 GB unified memory.
- 8-core Apple GPU / Metal-capable graphics.

Using `complex64`, the theoretical state vector at 16 GB is about `2^31` amplitudes. That does **not** mean a practical 31-qubit workflow: OS, Python, temporary arrays, plots, tests, and browser use need memory too. The release therefore advertises a conservative **~30-qubit safety estimate**, with comfortable demos far below that.

## Implemented algorithms

1. **Bell state** — demonstrates two-qubit entanglement, producing only `|00>` and `|11>` outcomes.
2. **GHZ state** — scales that all-or-nothing correlation to more qubits.
3. **Grover search** — uses oracle phase flip + diffuser/inversion around mean to amplify a marked item.
4. **QFT basis transform** — exact closed-form Quantum Fourier Transform for a basis state.
5. **Random circuit smoke demo** — exercises mixed single-qubit and CNOT layers.

## Benchmark snapshot on the target M1 iMac

A single Hadamard layer across all qubits measured locally:

| Qubits | Amplitudes | State memory | Hadamard layer time |
|---:|---:|---:|---:|
| 10 | 1,024 | ~0.0 MB | 0.46 ms |
| 16 | 65,536 | 0.5 MB | 13.59 ms |
| 20 | 1,048,576 | 8.0 MB | 132.89 ms |
| 22 | 4,194,304 | 32.0 MB | 487.98 ms |
| 24 | 16,777,216 | 128.0 MB | 2,394.40 ms |

Interpretation: the project should emphasize small, visual, correct quantum algorithms rather than pretending to compete with specialized GPU/HPC simulators.

## Sources and anchors

- Richard Feynman's original motivation for quantum simulation: classical computers struggle to simulate quantum systems efficiently.
- David Deutsch's universal quantum computer concept established the gate-model abstraction.
- Peter Shor's factoring algorithm and Lov Grover's database search algorithm are canonical examples of quantum speedups.
- Nielsen & Chuang, *Quantum Computation and Quantum Information*, remains the standard textbook for gates, circuits, Bell states, QFT, and measurement.
- Recent simulator literature continues to separate state-vector, tensor-network, and specialized simulation methods. Semantic Scholar/arXiv search surfaced e.g. “Efficient Quantum Circuit Simulation by Tensor Network Methods on Modern GPUs” (2023, arXiv:2310.03978), which reinforces the distinction between dense state-vector and tensor-network approaches.
- Apple Silicon facts used here were measured from the local host (`system_profiler`, `sysctl`, `uname`) rather than assumed.

## Honest caveat

This project is **not a quantum computer**. It is the closest useful software analogue available on the target hardware: a transparent, vectorized, local quantum circuit laboratory that shows how quantum states and algorithms behave while documenting the exponential wall that real quantum hardware is meant to overcome.
