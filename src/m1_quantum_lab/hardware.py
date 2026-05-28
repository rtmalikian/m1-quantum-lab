from __future__ import annotations

from dataclasses import dataclass
import math
import subprocess
from typing import Optional


@dataclass(frozen=True)
class CapacityEstimate:
    memory_bytes: int
    bytes_per_amplitude: int
    safety_fraction: float
    max_qubits: int
    recommended_qubits: int
    explanation: str


def _gib(bytes_value: int) -> float:
    return bytes_value / 1024**3


def estimate_state_vector_capacity(
    memory_bytes: int,
    dtype_bytes: int = 8,
    safety_fraction: float = 0.50,
) -> CapacityEstimate:
    """Estimate feasible qubit counts for a classical state-vector simulator.

    A full state vector stores 2**n complex amplitudes. On Apple Silicon we use
    complex64 by default (8 bytes/amplitude) because it doubles the reachable
    state size compared with complex128 while remaining accurate enough for
    educational circuits.
    """

    if memory_bytes <= 0:
        raise ValueError("memory_bytes must be positive")
    if dtype_bytes <= 0:
        raise ValueError("dtype_bytes must be positive")
    if not 0 < safety_fraction <= 1:
        raise ValueError("safety_fraction must be in (0, 1]")

    raw_amplitudes = memory_bytes // dtype_bytes
    safe_amplitudes = int(raw_amplitudes * safety_fraction)
    max_qubits = int(math.floor(math.log2(raw_amplitudes)))
    recommended_qubits = int(math.floor(math.log2(max(1, safe_amplitudes))))
    explanation = (
        f"With {_gib(memory_bytes):.2f} GiB RAM and {dtype_bytes} bytes/amplitude, "
        f"a full state vector tops out at ~2^{max_qubits} amplitudes. "
        f"A {safety_fraction:.0%} safety margin recommends <= {recommended_qubits} qubits."
    )
    return CapacityEstimate(
        memory_bytes=memory_bytes,
        bytes_per_amplitude=dtype_bytes,
        safety_fraction=safety_fraction,
        max_qubits=max_qubits,
        recommended_qubits=recommended_qubits,
        explanation=explanation,
    )


def _run_text(command: list[str]) -> Optional[str]:
    try:
        return subprocess.check_output(command, text=True, stderr=subprocess.DEVNULL).strip()
    except Exception:
        return None


def inspect_host() -> dict[str, str]:
    """Return non-sensitive host details relevant to simulator sizing."""

    brand = _run_text(["sysctl", "-n", "machdep.cpu.brand_string"]) or "Unknown CPU"
    mem = _run_text(["sysctl", "-n", "hw.memsize"]) or "0"
    cores = _run_text(["sysctl", "-n", "hw.ncpu"]) or "unknown"
    arch = _run_text(["uname", "-m"]) or "unknown"
    metal = "Apple Silicon / Metal-capable" if arch == "arm64" and "Apple" in brand else "Unknown"
    return {
        "cpu": brand,
        "architecture": arch,
        "cores": cores,
        "memory_bytes": mem,
        "accelerator": metal,
    }
