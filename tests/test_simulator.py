import math

import numpy as np
import pytest

from m1_quantum_lab.algorithms import bell_state, ghz_state, grover_search, qft_basis_state
from m1_quantum_lab.hardware import estimate_state_vector_capacity
from m1_quantum_lab.simulator import QuantumState


def assert_close(a, b, tol=1e-6):
    assert abs(a - b) <= tol


def test_zero_state_initializes_single_amplitude():
    qs = QuantumState(3)

    assert qs.state.shape == (8,)
    assert qs.state[0] == pytest.approx(1 + 0j)
    assert np.count_nonzero(qs.state[1:]) == 0


def test_hadamard_creates_equal_superposition_on_one_qubit():
    qs = QuantumState(1)
    qs.h(0)
    probs = qs.probabilities()

    assert_close(probs["0"], 0.5)
    assert_close(probs["1"], 0.5)


def test_bell_state_has_only_00_and_11_outcomes():
    qs = bell_state()
    probs = qs.probabilities()

    assert_close(probs["00"], 0.5)
    assert_close(probs["11"], 0.5)
    assert probs["01"] < 1e-8
    assert probs["10"] < 1e-8


def test_ghz_state_scales_entanglement_pattern_to_many_qubits():
    qs = ghz_state(4)
    probs = qs.probabilities()

    assert_close(probs["0000"], 0.5)
    assert_close(probs["1111"], 0.5)
    for basis, probability in probs.items():
        if basis not in {"0000", "1111"}:
            assert probability < 1e-8


def test_grover_search_amplifies_marked_two_qubit_state():
    qs = grover_search(num_qubits=2, marked="10", iterations=1)
    probs = qs.probabilities()

    assert probs["10"] > 0.999


def test_qft_on_basis_one_matches_expected_phases():
    qs = qft_basis_state(num_qubits=2, basis_index=1)
    expected = np.array([1, 1j, -1, -1j], dtype=np.complex64) / 2

    assert np.allclose(qs.state, expected, atol=1e-6)


def test_capacity_estimate_uses_state_vector_memory_math():
    cap = estimate_state_vector_capacity(memory_bytes=16 * 1024**3, dtype_bytes=8, safety_fraction=0.50)

    assert cap.max_qubits == 31
    assert cap.recommended_qubits == 30
    assert cap.bytes_per_amplitude == 8
    assert "16.00 GiB" in cap.explanation
