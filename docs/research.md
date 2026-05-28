# Research Notes: What is the closest thing to quantum computing on a Mac?

## Executive answer

A Mac cannot become a physical quantum computer by software alone: it has classical CPU cores, GPU hardware, DRAM/unified memory, and no controllable qubits, dilution refrigerator, photonic/ion-trap hardware, or quantum measurement stack. The closest faithful implementation is therefore a **classical quantum circuit simulator**: store a vector of complex probability amplitudes and apply unitary gate matrices exactly enough for educational algorithms.

For common Macs, the best default is a **dense state-vector simulator using `complex64` NumPy arrays**. On Apple Silicon, native ARM64 NumPy wheels can use optimized vector math. On Intel Macs, the same Python/NumPy path works through CPU vector math and local BLAS/Accelerate support. The implementation is portable while still surfacing hardware-specific capacity estimates.

## Approaches compared

| Approach | What it simulates | Strength | Weakness | Fit for Macs |
|---|---|---:|---:|---|
| Dense state vector | Exact pure-state amplitudes over `2^n` basis states | Simple, transparent, supports universal gates | Memory doubles per qubit | Best general-purpose educational fit |
| Tensor networks / MPS | Circuits with limited entanglement | Can reach more qubits when entanglement is low | More complex; poor for high-entanglement circuits | Future extension |
| Stabilizer simulation | Clifford circuits only | Thousands of qubits possible | Cannot simulate universal algorithms like Grover/Shor without approximation | Useful extension for Clifford demos |
| Quantum annealing emulator | Optimization dynamics | Good for Ising/QUBO intuition | Not universal gate-model QC | Out of scope for this release |
| Cloud quantum hardware | Real qubits via IBM/AWS/etc. | Actual noisy QPUs | Requires accounts/network; limited access | Good optional integration later |

## Why dense state-vector first

A gate-model quantum computer with `n` ideal qubits is described by a complex vector with `2^n` amplitudes. A one-qubit gate updates pairs of amplitudes; a controlled gate swaps or phases selected amplitude pairs. These operations are vectorizable array transforms, so consumer Macs can run them efficiently for small educational circuits.

Memory is the real limit:

- `complex64`: 8 bytes/amplitude.
- `complex128`: 16 bytes/amplitude.
- `n` qubits require `2^n * bytes_per_amplitude` bytes before overhead.

Examples:

| RAM | theoretical complex64 ceiling | safer 50% ceiling |
|---:|---:|---:|
| 8 GiB | ~30 qubits | ~29 qubits |
| 16 GiB | ~31 qubits | ~30 qubits |
| 32 GiB | ~32 qubits | ~31 qubits |
| 64 GiB | ~33 qubits | ~32 qubits |

These are capacity estimates, not usability guarantees. OS memory, Python overhead, temporary arrays, plots, browsers, and other apps reduce practical limits. Interactive demos should stay much smaller.

## Implemented algorithms

1. **Bell state** — demonstrates two-qubit entanglement, producing only `|00>` and `|11>` outcomes.
2. **GHZ state** — scales that all-or-nothing correlation to more qubits.
3. **Grover search** — uses oracle phase flip + diffuser/inversion around mean to amplify a marked item.
4. **QFT basis transform** — exact closed-form Quantum Fourier Transform for a basis state.
5. **Random circuit smoke demo** — exercises mixed single-qubit and CNOT layers.

## UI rationale

The interactive web UI exists because quantum concepts are visual: interference, measurement probabilities, and entanglement are easier to understand when users can change presets/gates and see probabilities shift instantly. The UI runs a small JavaScript state-vector simulator in the browser for responsiveness, while the Python package remains the tested CLI/library implementation.

## Sources and anchors

- Richard Feynman's original motivation for quantum simulation: classical computers struggle to simulate quantum systems efficiently.
- David Deutsch's universal quantum computer concept established the gate-model abstraction.
- Peter Shor's factoring algorithm and Lov Grover's database search algorithm are canonical examples of quantum speedups.
- Nielsen & Chuang, *Quantum Computation and Quantum Information*, remains the standard textbook for gates, circuits, Bell states, QFT, and measurement.
- Recent simulator literature continues to separate state-vector, tensor-network, and specialized simulation methods. Semantic Scholar/arXiv search surfaced e.g. “Efficient Quantum Circuit Simulation by Tensor Network Methods on Modern GPUs” (2023, arXiv:2310.03978), reinforcing the distinction between dense state-vector and tensor-network approaches.

## Honest caveat

This project is **not a quantum computer**. It is the closest useful software analogue available on a Mac: a transparent, vectorized, local quantum circuit laboratory that shows how quantum states and algorithms behave while documenting the exponential wall that real quantum hardware is meant to overcome.
