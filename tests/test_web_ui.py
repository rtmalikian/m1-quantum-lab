from pathlib import Path


WEB_INDEX = Path(__file__).resolve().parents[1] / "web" / "index.html"


def test_web_ui_exposes_interactive_quantum_controls():
    html = WEB_INDEX.read_text()

    required_tokens = [
        "Quantum Mac Lab",
        "data-preset=\"bell\"",
        "data-preset=\"ghz\"",
        "data-preset=\"grover\"",
        "id=\"qubitCount\"",
        "id=\"probabilityChart\"",
        "id=\"blochCanvas\"",
        "function simulate",
        "function applyGate",
        "function estimateCapacity",
    ]
    for token in required_tokens:
        assert token in html


def test_web_ui_mentions_support_for_multiple_mac_families():
    html = WEB_INDEX.read_text()

    assert "Apple Silicon" in html
    assert "Intel Mac" in html
    assert "not just M1" in html
