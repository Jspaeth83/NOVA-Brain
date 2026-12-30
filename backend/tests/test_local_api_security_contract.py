"""Security regression checks for the local-only desktop API."""
import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_cloud_gateway_does_not_include_legacy_local_routers():
    source = (ROOT / 'backend/api/cloud_app.py').read_text(encoding='utf-8')
    tree = ast.parse(source)
    imports = [node.module for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)]
    assert 'backend.api.main' not in imports
    assert 'backend.api.routes.workspace' not in imports
    assert 'backend.api.routes.documents' not in imports


def test_local_api_does_not_use_wildcard_cors_origin():
    source = (ROOT / 'backend/api/main.py').read_text(encoding='utf-8')
    tree = ast.parse(source)
    for node in ast.walk(tree):
        if isinstance(node, ast.keyword) and node.arg == 'allow_origins':
            if isinstance(node.value, ast.List):
                values = [elt.value for elt in node.value.elts if isinstance(elt, ast.Constant)]
                assert '*' not in values


def test_release_gate_is_present_and_blocks_unverified_release():
    import subprocess
    import sys
    result = subprocess.run([sys.executable, str(ROOT / 'scripts/check_commercial_release.py')], cwd=ROOT, capture_output=True, text=True)
    assert result.returncode != 0
    assert 'COMMERCIAL RELEASE BLOCKED' in result.stdout
