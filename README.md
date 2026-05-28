# M1 Quantum Lab: Apple Silicon Quantum Computing Simulator

**Run the closest practical thing to quantum computing on a 2021 M1 iMac: a local, vectorized quantum circuit simulator for Bell states, GHZ entanglement, Grover search, QFT, and honest state-vector limits.**

![M1 Quantum Lab dashboard](docs/assets/m1-quantum-lab-dashboard.png)

## Why this exists

A 2021 iMac with Apple M1 silicon is not a physical quantum computer. It has no controllable qubits. But it can run a faithful **classical state-vector simulation** of ideal quantum circuits, which is the closest useful software analogue available on the machine.

M1 Quantum Lab turns that into a practical local project:

- Apple Silicon/ARM64 friendly Python + NumPy implementation.
- Dense `complex64` state-vector engine for educational quantum circuits.
- Bell, GHZ, Grover search, QFT, and random-circuit demos.
- Hardware-aware qubit capacity estimates for 16 GB unified memory.
- Screenshot generation for visual README demos.
- Tests covering core quantum behaviors.

## Screenshots

### Bell-state entanglement

![Bell state probabilities](docs/assets/bell-state-probabilities.png)

### Grover search amplification

![Grover search amplification](docs/assets/grover-search-amplification.png)

### GHZ all-or-nothing correlation

![GHZ state probabilities](docs/assets/ghz-state-probabilities.png)

## Quick start

```bash
git clone https://github.com/rtmalikian/m1-quantum-lab.git
cd m1-quantum-lab
python3 -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
```

Run demos:

```bash
m1-quantum-lab bell --shots 16
m1-quantum-lab ghz --qubits 5
m1-quantum-lab grover --qubits 4
m1-quantum-lab qft --qubits 3
m1-quantum-lab hardware
```

Run tests:

```bash
pytest
```

Regenerate screenshots:

```bash
python scripts/generate_screenshots.py
```

## Example CLI output

```text
M1 Quantum Lab demo: bell (2 qubits, 4 amplitudes)
Simulated in 0.08 ms using dense NumPy state-vector math.

|11> 50.000% ████████████████████
|00> 50.000% ████████████████████
|10>  0.000%
|01>  0.000%

Samples:
{
  "00": 8,
  "11": 8
}
```

## How it works

The simulator stores the complete quantum state as a vector of complex amplitudes:

```text
n qubits -> 2^n amplitudes
```

Single-qubit gates update amplitude pairs. Controlled gates use bit masks to swap or phase selected amplitudes. Measurement probabilities are `abs(amplitude)^2`.

```python
from m1_quantum_lab import QuantumState

qs = QuantumState(2)
qs.h(1).cnot(control=1, target=0)
print(qs.probabilities())
# {'00': 0.4999999701976776, '01': 0.0, '10': 0.0, '11': 0.4999999701976776}
```

## Apple M1 design notes

Local hardware inspection for the target iMac reported:

- Apple M1 / ARM64.
- 8 CPU cores.
- 16 GB unified memory.
- Apple GPU with Metal support.

The default engine uses `complex64` amplitudes: 8 bytes per amplitude. That makes memory the bottleneck:

| Qubits | Amplitudes | State memory |
|---:|---:|---:|
| 20 | 1,048,576 | 8 MB |
| 24 | 16,777,216 | 128 MB |
| 28 | 268,435,456 | 2 GB |
| 30 | 1,073,741,824 | 8 GB |
| 31 | 2,147,483,648 | 16 GB before overhead |

The project reports a conservative ~30-qubit recommendation on a 16 GB machine, but interactive demos should stay much smaller.

## Benchmarks from the target M1 iMac

Single Hadamard layer across all qubits:

| Qubits | Amplitudes | State memory | Time |
|---:|---:|---:|---:|
| 10 | 1,024 | ~0.0 MB | 0.46 ms |
| 16 | 65,536 | 0.5 MB | 13.59 ms |
| 20 | 1,048,576 | 8.0 MB | 132.89 ms |
| 22 | 4,194,304 | 32.0 MB | 487.98 ms |
| 24 | 16,777,216 | 128.0 MB | 2,394.40 ms |

## What this is — and is not

✅ It is a local quantum circuit simulator.  
✅ It is useful for learning superposition, interference, entanglement, Grover search, and QFT.  
✅ It is optimized for clarity and Apple Silicon-friendly vectorized arrays.  

❌ It is not a real quantum processing unit.  
❌ It does not produce quantum speedups.  
❌ It cannot escape the exponential memory wall of classical simulation.

## Research and design docs

- [Research notes](docs/research.md)
- [Architecture/design notes](docs/design.md)

## Roadmap

- Optional Metal/MPS backend via PyTorch or MLX.
- Tensor-network backend for low-entanglement circuits.
- Stabilizer backend for Clifford circuits.
- Browser-based draggable circuit UI.
- Optional cloud quantum provider comparison.

## SEO keywords

Quantum computing simulator, Apple Silicon quantum simulator, M1 quantum computing, Python quantum circuit simulator, Grover search simulator, Bell state simulator, QFT simulator, state-vector quantum simulator, local quantum computing lab.

## License

MIT
