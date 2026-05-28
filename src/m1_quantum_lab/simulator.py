from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable

import numpy as np

SQRT2_INV = np.float32(1 / np.sqrt(2))
I = np.eye(2, dtype=np.complex64)
X = np.array([[0, 1], [1, 0]], dtype=np.complex64)
Y = np.array([[0, -1j], [1j, 0]], dtype=np.complex64)
Z = np.array([[1, 0], [0, -1]], dtype=np.complex64)
H = SQRT2_INV * np.array([[1, 1], [1, -1]], dtype=np.complex64)
S = np.array([[1, 0], [0, 1j]], dtype=np.complex64)
T = np.array([[1, 0], [0, np.exp(1j * np.pi / 4)]], dtype=np.complex64)


@dataclass
class QuantumState:
    """Dense state-vector quantum simulator.

    Qubit 0 is the least-significant bit in the amplitude index. Basis labels are
    printed in conventional big-endian order, so index 3 on 2 qubits appears as
    "11".
    """

    num_qubits: int
    dtype: np.dtype = np.complex64
    state: np.ndarray = field(init=False)

    def __post_init__(self) -> None:
        if self.num_qubits < 1:
            raise ValueError("num_qubits must be >= 1")
        if self.num_qubits > 30:
            raise ValueError("Refusing to allocate >30 dense qubits by default")
        self.state = np.zeros(1 << self.num_qubits, dtype=self.dtype)
        self.state[0] = 1 + 0j

    @classmethod
    def from_basis(cls, num_qubits: int, basis_index: int, dtype: np.dtype = np.complex64) -> "QuantumState":
        qs = cls(num_qubits=num_qubits, dtype=dtype)
        if not 0 <= basis_index < (1 << num_qubits):
            raise ValueError("basis_index outside state space")
        qs.state[:] = 0
        qs.state[basis_index] = 1 + 0j
        return qs

    def copy(self) -> "QuantumState":
        clone = QuantumState(self.num_qubits, self.dtype)
        clone.state = self.state.copy()
        return clone

    def apply_single_qubit(self, gate: np.ndarray, qubit: int) -> "QuantumState":
        self._check_qubit(qubit)
        gate = np.asarray(gate, dtype=self.dtype)
        if gate.shape != (2, 2):
            raise ValueError("single-qubit gate must be 2x2")

        step = 1 << qubit
        block = step << 1
        offsets = np.arange(step)
        bases = np.arange(0, self.state.size, block)[:, None]
        i0 = (bases + offsets).reshape(-1)
        i1 = i0 + step

        a = self.state[i0].copy()
        b = self.state[i1].copy()
        self.state[i0] = gate[0, 0] * a + gate[0, 1] * b
        self.state[i1] = gate[1, 0] * a + gate[1, 1] * b
        return self

    def h(self, qubit: int) -> "QuantumState":
        return self.apply_single_qubit(H, qubit)

    def x(self, qubit: int) -> "QuantumState":
        return self.apply_single_qubit(X, qubit)

    def y(self, qubit: int) -> "QuantumState":
        return self.apply_single_qubit(Y, qubit)

    def z(self, qubit: int) -> "QuantumState":
        return self.apply_single_qubit(Z, qubit)

    def s(self, qubit: int) -> "QuantumState":
        return self.apply_single_qubit(S, qubit)

    def t(self, qubit: int) -> "QuantumState":
        return self.apply_single_qubit(T, qubit)

    def phase(self, qubit: int, theta: float) -> "QuantumState":
        gate = np.array([[1, 0], [0, np.exp(1j * theta)]], dtype=self.dtype)
        return self.apply_single_qubit(gate, qubit)

    def cnot(self, control: int, target: int) -> "QuantumState":
        self._check_two_qubits(control, target)
        indices = np.arange(self.state.size)
        mask = (((indices >> control) & 1) == 1) & (((indices >> target) & 1) == 0)
        i0 = indices[mask]
        i1 = i0 ^ (1 << target)
        self.state[i0], self.state[i1] = self.state[i1].copy(), self.state[i0].copy()
        return self

    def controlled_phase(self, control: int, target: int, theta: float) -> "QuantumState":
        self._check_two_qubits(control, target)
        indices = np.arange(self.state.size)
        mask = (((indices >> control) & 1) == 1) & (((indices >> target) & 1) == 1)
        self.state[mask] *= np.asarray(np.exp(1j * theta), dtype=self.dtype)
        return self

    def oracle_phase_flip(self, marked: str | int) -> "QuantumState":
        idx = self._basis_to_index(marked)
        self.state[idx] *= -1
        return self

    def diffuser(self) -> "QuantumState":
        """Inversion around the mean used by Grover's algorithm."""

        mean = np.mean(self.state)
        self.state[:] = 2 * mean - self.state
        return self

    def normalize(self) -> "QuantumState":
        norm = np.linalg.norm(self.state)
        if norm == 0:
            raise ValueError("cannot normalize zero state")
        self.state /= norm
        return self

    def probabilities(self, threshold: float = 0.0) -> dict[str, float]:
        probs = np.abs(self.state) ** 2
        out: dict[str, float] = {}
        for idx, prob in enumerate(probs):
            value = float(prob)
            if value >= threshold:
                out[self.format_basis(idx)] = value
        return out

    def top_probabilities(self, k: int = 8) -> list[tuple[str, float]]:
        probs = np.abs(self.state) ** 2
        order = np.argsort(probs)[::-1][:k]
        return [(self.format_basis(int(idx)), float(probs[idx])) for idx in order]

    def sample(self, shots: int = 1024, seed: int | None = None) -> dict[str, int]:
        if shots <= 0:
            raise ValueError("shots must be positive")
        rng = np.random.default_rng(seed)
        probs = np.abs(self.state) ** 2
        probs = probs / probs.sum()
        draws = rng.choice(self.state.size, size=shots, p=probs)
        labels, counts = np.unique(draws, return_counts=True)
        return {self.format_basis(int(label)): int(count) for label, count in zip(labels, counts)}

    def format_basis(self, index: int) -> str:
        return format(index, f"0{self.num_qubits}b")

    def _basis_to_index(self, marked: str | int) -> int:
        if isinstance(marked, str):
            if len(marked) != self.num_qubits or any(c not in "01" for c in marked):
                raise ValueError("basis string must match num_qubits and contain only 0/1")
            return int(marked, 2)
        if not 0 <= marked < self.state.size:
            raise ValueError("basis index outside state space")
        return int(marked)

    def _check_qubit(self, qubit: int) -> None:
        if not 0 <= qubit < self.num_qubits:
            raise ValueError(f"qubit {qubit} outside 0..{self.num_qubits - 1}")

    def _check_two_qubits(self, control: int, target: int) -> None:
        self._check_qubit(control)
        self._check_qubit(target)
        if control == target:
            raise ValueError("control and target must be different")
