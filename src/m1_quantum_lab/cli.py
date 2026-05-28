from __future__ import annotations

import argparse
import json
import time

from .algorithms import bell_state, ghz_state, grover_search, qft_basis_state, random_circuit
from .hardware import estimate_state_vector_capacity, inspect_host


def _print_top(state, k=8):
    for basis, prob in state.top_probabilities(k):
        bar = "█" * int(round(prob * 40))
        print(f"|{basis}> {prob:7.3%} {bar}")


def run_demo(name: str, qubits: int, shots: int) -> None:
    start = time.perf_counter()
    if name == "bell":
        qs = bell_state()
    elif name == "ghz":
        qs = ghz_state(qubits)
    elif name == "grover":
        marked = "1" + "0" * (qubits - 1)
        qs = grover_search(qubits, marked=marked)
    elif name == "qft":
        qs = qft_basis_state(qubits, basis_index=1)
    elif name == "random":
        qs = random_circuit(qubits, depth=qubits * 4, seed=42)
    else:
        raise ValueError(f"Unknown demo: {name}")
    elapsed = (time.perf_counter() - start) * 1000
    print(f"M1 Quantum Lab demo: {name} ({qs.num_qubits} qubits, {qs.state.size:,} amplitudes)")
    print(f"Simulated in {elapsed:.2f} ms using dense NumPy state-vector math.\n")
    _print_top(qs)
    if shots:
        print("\nSamples:")
        print(json.dumps(qs.sample(shots=shots, seed=7), indent=2, sort_keys=True))


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Apple Silicon friendly quantum computing simulator demos")
    parser.add_argument("demo", choices=["bell", "ghz", "grover", "qft", "random", "hardware"], nargs="?", default="bell")
    parser.add_argument("--qubits", type=int, default=4, help="number of qubits for scalable demos")
    parser.add_argument("--shots", type=int, default=0, help="sample measurements after simulation")
    args = parser.parse_args(argv)

    if args.demo == "hardware":
        host = inspect_host()
        memory = int(host.get("memory_bytes") or 0)
        cap = estimate_state_vector_capacity(memory_bytes=memory, dtype_bytes=8, safety_fraction=0.50)
        print(json.dumps({"host": host, "capacity": cap.__dict__}, indent=2))
        return

    run_demo(args.demo, qubits=args.qubits, shots=args.shots)


if __name__ == "__main__":
    main()
