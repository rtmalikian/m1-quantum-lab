from __future__ import annotations

import math

import numpy as np

from .simulator import QuantumState


def bell_state() -> QuantumState:
    qs = QuantumState(2)
    qs.h(1).cnot(control=1, target=0)
    return qs


def ghz_state(num_qubits: int = 3) -> QuantumState:
    if num_qubits < 2:
        raise ValueError("GHZ state needs at least two qubits")
    qs = QuantumState(num_qubits)
    lead = num_qubits - 1
    qs.h(lead)
    for target in range(num_qubits - 1):
        qs.cnot(control=lead, target=target)
    return qs


def grover_search(num_qubits: int, marked: str | int, iterations: int | None = None) -> QuantumState:
    qs = QuantumState(num_qubits)
    for q in range(num_qubits):
        qs.h(q)
    if iterations is None:
        iterations = max(1, round((math.pi / 4) * math.sqrt(2**num_qubits)))
    for _ in range(iterations):
        qs.oracle_phase_flip(marked)
        qs.diffuser()
    return qs.normalize()


def qft_basis_state(num_qubits: int, basis_index: int) -> QuantumState:
    """Return the exact QFT of a computational-basis state.

    This direct formula is stable and clear for educational use:
    QFT|x> = 1/sqrt(N) sum_y exp(2π i x y / N)|y>.
    """

    qs = QuantumState.from_basis(num_qubits, basis_index)
    n = 1 << num_qubits
    y = np.arange(n, dtype=np.float32)
    phase = np.exp(2j * np.pi * basis_index * y / n).astype(np.complex64)
    qs.state = phase / np.sqrt(n)
    return qs


def random_circuit(num_qubits: int = 8, depth: int = 20, seed: int | None = None) -> QuantumState:
    rng = np.random.default_rng(seed)
    qs = QuantumState(num_qubits)
    for _ in range(depth):
        q = int(rng.integers(0, num_qubits))
        gate = rng.choice(["h", "x", "z", "t"])
        getattr(qs, gate)(q)
        if num_qubits > 1 and rng.random() < 0.45:
            control, target = rng.choice(num_qubits, size=2, replace=False)
            qs.cnot(int(control), int(target))
    return qs.normalize()
