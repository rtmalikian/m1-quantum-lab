from __future__ import annotations

from dataclasses import dataclass
import math
import os
import platform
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

    A full state vector stores 2**n complex amplitudes. The default complex64
    format uses 8 bytes/amplitude, which doubles the reachable state size versus
    complex128 while remaining accurate enough for educational circuits.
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


def classify_host(cpu: str, arch: str, model: str = "", memory_bytes: str | int = "0") -> dict[str, str]:
    """Classify a host without assuming the project runs only on an M1 iMac."""

    cpu_clean = cpu or "Unknown CPU"
    arch_clean = arch or "unknown"
    model_clean = model or "unknown"
    memory_clean = str(memory_bytes or "0")
    model_lower = model_clean.lower()
    cpu_lower = cpu_clean.lower()

    is_mac = model_lower.startswith(("mac", "imac", "macbook", "macmini", "macpro")) or "apple" in cpu_lower

    if "apple" in cpu_lower and arch_clean == "arm64":
        mac_family = "Apple Silicon Mac"
        chip_family = "Apple M-series"
        accelerator = "Metal-capable Apple GPU"
        platform_name = "macOS"
        support_note = "Supported classical quantum simulation host; optimized for ARM64 NumPy wheels."
    elif is_mac and arch_clean in {"x86_64", "i386", "i686"}:
        mac_family = "Intel Mac"
        chip_family = "Intel x86_64"
        accelerator = "CPU vector math; optional Metal GPU experiments"
        platform_name = "macOS"
        support_note = "Supported classical quantum simulation host; use smaller demos than Apple Silicon if memory/BLAS is slower."
    elif is_mac:
        mac_family = "Mac"
        chip_family = arch_clean
        accelerator = "CPU vector math"
        platform_name = "macOS"
        support_note = "Supported classical quantum simulation host with generic Python/NumPy path."
    else:
        mac_family = "Non-Mac / unknown"
        chip_family = arch_clean
        accelerator = "CPU vector math"
        platform_name = "Portable Python host"
        support_note = "Portable classical simulator path; hardware acceleration depends on local NumPy/BLAS."

    return {
        "cpu": cpu_clean,
        "architecture": arch_clean,
        "model": model_clean,
        "memory_bytes": memory_clean,
        "platform": platform_name,
        "mac_family": mac_family,
        "chip_family": chip_family,
        "accelerator": accelerator,
        "support_note": support_note,
    }


def _run_text(command: list[str]) -> Optional[str]:
    try:
        return subprocess.check_output(command, text=True, stderr=subprocess.DEVNULL).strip()
    except Exception:
        return None


def inspect_host() -> dict[str, str]:
    """Return non-sensitive host details relevant to simulator sizing."""

    brand = _run_text(["sysctl", "-n", "machdep.cpu.brand_string"]) or platform.processor() or "Unknown CPU"
    mem = _run_text(["sysctl", "-n", "hw.memsize"]) or "0"
    cores = _run_text(["sysctl", "-n", "hw.ncpu"]) or str(os.cpu_count() or "unknown")
    arch = _run_text(["uname", "-m"]) or platform.machine() or "unknown"
    model = _run_text(["sysctl", "-n", "hw.model"]) or platform.node() or "unknown"
    profile = classify_host(cpu=brand, arch=arch, model=model, memory_bytes=mem)
    profile["cores"] = cores
    return profile
