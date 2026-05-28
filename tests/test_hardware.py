from m1_quantum_lab.hardware import classify_host, estimate_state_vector_capacity


def test_classify_host_identifies_apple_silicon_mac_without_m1_specific_assumption():
    profile = classify_host(cpu="Apple M3 Pro", arch="arm64", model="MacBookPro18,3", memory_bytes="38654705664")

    assert profile["platform"] == "macOS"
    assert profile["mac_family"] == "Apple Silicon Mac"
    assert profile["chip_family"] == "Apple M-series"
    assert profile["accelerator"] == "Metal-capable Apple GPU"
    assert "M3 Pro" in profile["cpu"]


def test_classify_host_identifies_intel_mac_as_supported_classical_simulator_host():
    profile = classify_host(cpu="Intel(R) Core(TM) i7-8700B CPU", arch="x86_64", model="iMac19,1", memory_bytes="34359738368")

    assert profile["platform"] == "macOS"
    assert profile["mac_family"] == "Intel Mac"
    assert profile["chip_family"] == "Intel x86_64"
    assert profile["accelerator"] == "CPU vector math; optional Metal GPU experiments"
    assert profile["support_note"].startswith("Supported classical quantum simulation host")


def test_classify_host_handles_non_mac_as_portable_python_host():
    profile = classify_host(cpu="AMD Ryzen 9", arch="x86_64", model="Workstation", memory_bytes="17179869184")

    assert profile["platform"] == "Portable Python host"
    assert profile["mac_family"] == "Non-Mac / unknown"
    assert profile["chip_family"] == "x86_64"


def test_capacity_estimate_language_is_not_apple_silicon_specific():
    cap = estimate_state_vector_capacity(memory_bytes=32 * 1024**3, dtype_bytes=8, safety_fraction=0.50)

    assert cap.max_qubits == 32
    assert cap.recommended_qubits == 31
    assert "Apple Silicon" not in cap.explanation
    assert "32.00 GiB" in cap.explanation
