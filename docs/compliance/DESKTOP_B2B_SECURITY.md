# NOVA Brain - B2B Windows desktop security baseline

Status: engineering baseline, NOT a certification or permission to sell.

## Approved first-release scope
- Licensed only to professional customers (B2B), installed locally on Windows.
- The commercial backend and Ollama/Qwen are intended to run locally.
- Cloud/SaaS and consumer sales are outside this first-release scope; their code paths must not be assumed compliant.
- User documents, customers, suppliers, prices and commissions must come from authorized imports, never sample records embedded in production.

## Threat model and acceptance criteria
| Threat | Required mitigation | Evidence required |
| --- | --- | --- |
| Other computers reach the local API | Bind FastAPI to `127.0.0.1` only; verify remotely inaccessible | Network test on packaged Windows build |
| Another local process calls sensitive endpoints | Loopback is NOT authentication; design an app-scoped session token, strict origin checks, and endpoint authorization | End-to-end tests for unauthorized calls |
| Cross-user access to files | Use per-user OS data directories, restrictive permissions and validated file paths | Tests with two Windows accounts |
| Malicious document or path traversal | Enforce allowed roots, file types, size limits and parser sandboxing where possible | Fuzz/negative import tests |
| Secrets leak in logs, code or packages | Scan all packaged files and logs; store secrets in OS-protected storage | Secret scan report |
| Lost or corrupted documents | Versioned backups, restore procedure, retention and deletion rules | Successful restore on a clean PC |
| Vulnerable dependencies or model components | Generate SBOM, review licences, monitor advisories and provide signed updates | SBOM, notices, update tests |
| Prompt injection and false commercial claims | Treat imported text as untrusted; preserve sources; require human review | Adversarial document and Qwen evaluation |

## Existing code observations
`backend/sidecar.py` binds to loopback at port 8000 and monitors the parent process. This is positive but insufficient: any process running under the same OS user may attempt requests to a loopback service. Do not equate loopback binding with access control.

`backend/api/main.py` exposes many local routes; these require endpoint-level authorization review before a commercial release. The separate cloud gateway must not import these routes.

## Release procedure
1. Run automated checks and keep logs tied to the commit SHA.
2. Perform manual Windows network, account isolation, backup/restore and installation tests.
3. Obtain a security review and legal review of actual features and data flows.
4. Record evidence in `docs/compliance/release_evidence.json` without including personal data or secrets.
5. Do not ship while the release gate fails; passing the gate alone does not constitute legal conformity.
