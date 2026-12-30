"""Static guardrails for the packaged local server; not a penetration test."""
import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_sidecar_binds_loopback_only():
    tree = ast.parse((ROOT / "backend/sidecar.py").read_text(encoding="utf-8"))
    host = [node for node in tree.body if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "HOST" for t in node.targets)]
    assert len(host) == 1
    assert isinstance(host[0].value, ast.Constant)
    assert host[0].value.value == "127.0.0.1"


def test_sidecar_launch_uses_declared_host():
    tree = ast.parse((ROOT / "backend/sidecar.py").read_text(encoding="utf-8"))
    calls = [node for node in ast.walk(tree) if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "run" and isinstance(node.func.value, ast.Name) and node.func.value.id == "uvicorn"]
    assert len(calls) == 1
    hosts = [keyword.value for keyword in calls[0].keywords if keyword.arg == "host"]
    assert len(hosts) == 1 and isinstance(hosts[0], ast.Name) and hosts[0].id == "HOST"
