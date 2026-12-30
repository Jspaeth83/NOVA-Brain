# NOVA Brain: commercial release control

This is a **release gate**, not a compliance certificate. Do not sell or advertise the product as GDPR/AI Act/CRA compliant solely because this file exists.

## Current scope
Windows local installation intended for professional customers in France and the EU. Cloud/SaaS and consumer sales require additional assessment. No client data, API keys, identity numbers or contracts belong in this public evidence register.

## Gate
From the repository root, run `python scripts/check_commercial_release.py`. It must return nonzero while any requirement is pending. `verified` is allowed only after a reviewer has documented the control, with a meaningful `evidence` reference, `reviewer`, and `reviewed_on` date. Never mark a control verified just to pass CI.

## Work to complete
1. Confirm the seller's actual legal activity and identity and publish accurate legal notices where applicable.
2. Have a lawyer validate B2B licence/CGV, warranties, support, updates and liability. Prepare consumer-specific terms if consumers can buy.
3. Inventory all personal-data processing, retention, legal bases, recipients, cloud transfers, support access, and data subject rights. Determine controller/processor roles per processing activity and sign Article 28 terms when applicable.
4. Test local API exposure, file access controls, cross-user isolation, update mechanism, secret storage, restore from backup, and vulnerability response. Document test results.
5. Inventory Python/JS/Rust dependencies, icons, media, Ollama and Qwen model licence/version/redistribution terms; provide required notices.
6. Classify each AI feature under the EU AI Act and document applicable transparency duties and human oversight.
7. Assess Cyber Resilience Act applicability, technical documentation, security update period, vulnerability reporting and conformity assessment timetable.
8. Test the signed Windows installer on a clean machine with no Python, Node or developer tools installed.

## Important technical limitation
The existing `backend.api.main` is a local development API, not a hardened internet-facing multi-tenant service. Do not expose it publicly merely to satisfy a deployment requirement. The cloud gateway is a distinct component and must be assessed separately.

## Sources to review
- CNIL: https://<scrubbed-url-domain>/fr/sous-traitant
- European Commission AI Act transparency: https://<scrubbed-url-domain>/en/policies/guidelines-ai-transparency-obligations
- European Commission Cyber Resilience Act: https://<scrubbed-url-domain>/en/policies/cyber-resilience-act
- French legal notices: https://<scrubbed-url-domain>/vosdroits/F37351
- French sales terms: https://<scrubbed-url-domain>/vosdroits/F33527
