"""Heuristic audit of suspicious commercial literals in production source.

Reports candidates for manual review; never assumes every literal is fake.
Run from repository root. Excludes tests, documentation and dependencies.
"""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
SCAN = (ROOT / 'backend', ROOT / 'frontend' / 'src')
EXTENSIONS = {'.py', '.ts', '.tsx', '.js', '.jsx', '.json'}
SKIP = {'tests', 'test', 'node_modules', 'dist', 'build', '__pycache__', '.git'}
PATTERNS = {
    'example_record': re.compile(r'(?i)\b(?:mock|fake|dummy|demo|sample)\s*(?:clients?|customers?|suppliers?|products?|sales?|orders?)\b'),
    'commercial_literal': re.compile(r'(?i)["\'](?:client|supplier|fournisseur|produit|commission|revenue|chiffre_affaires|prix|price)["\']\s*:\s*(?:["\'][^"\']+["\']|\d+(?:\.\d+)?)'),
    'demo_fallback': re.compile(r'(?i)(?:fallback|default|initial)(?:_|\s)*(?:clients?|suppliers?|products?|sales?|commissions?)'),
}


def audit():
    findings = []
    for folder in SCAN:
        if not folder.exists():
            continue
        for path in folder.rglob('*'):
            if not path.is_file() or path.suffix not in EXTENSIONS or any(part in SKIP or part.startswith('test_') for part in path.parts):
                continue
            if path.stat().st_size > 2_000_000:
                continue
            try:
                lines = path.read_text(encoding='utf-8').splitlines()
            except (UnicodeError, OSError):
                continue
            for number, line in enumerate(lines, 1):
                if line.lstrip().startswith(('#', '//', '*')):
                    continue
                for label, pattern in PATTERNS.items():
                    if pattern.search(line):
                        findings.append((path.relative_to(ROOT).as_posix(), number, label))
    return findings


if __name__ == '__main__':
    findings = audit()
    for path, number, label in findings:
        print(f'{path}:{number}: {label}')
    print(f'{len(findings)} candidate(s) to review. Zero matches is not proof of absence.')
    sys.exit(0)
