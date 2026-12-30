# NOVA Brain - actions that require the owner or external professionals

The repository contains a release-evidence gate, but **NOVA Brain is not certified compliant or ready for sale**. Do not mark controls as verified without evidence. Keep sensitive contracts, client documents, credentials and personal data out of GitHub.

## 1. Owner decisions and documents
- [ ] Confirm the legal seller of the software, registration/activity scope, professional contact details and intended countries of sale. Ask the relevant registry/accountant whether a software activity declaration update is necessary.
- [ ] Decide whether the first product is strictly B2B Windows desktop, or also SaaS/consumer; record the actual data flows and services activated. Each distribution mode needs its own assessment.
- [ ] Set licence pricing, term, permitted users/devices, support, updates, maintenance and end-of-contract data handling.
- [ ] Commission a French/EU digital-law lawyer to review the licence, CGV, applicable legal notices, liability terms and privacy materials.
- [ ] Designate a privacy contact and document actual processing purposes, legal bases, retention periods, processors and international transfers. Arrange Article 28 agreements where required.

## 2. Owner-run technical acceptance
- [ ] On a Windows PC, pull the approved GitHub commit and run all backend/frontend tests; retain the logs and commit SHA.
- [ ] Confirm the FastAPI backend listens on loopback only in the packaged product. Check access from another machine is blocked.
- [ ] Test with two distinct user profiles and separate document collections. Confirm cross-user document access is impossible.
- [ ] Import PDF/Excel/Word with real authorized documents, validate provenance and check that Ollama/Qwen never invents prices or customer facts.
- [ ] Test encrypted backup and restoration, including recovery on another PC and removal of data after uninstall if requested.
- [ ] Build and test the Windows installer on a clean PC, check updates and code-signing/SmartScreen behavior.
- [ ] Arrange independent security review and vulnerability testing before selling.

## 3. Licensing and regulatory evidence
- [ ] Inventory exact packaged dependency versions and their redistribution licences, including Ollama, the selected Qwen model weights, Rust, Python, npm packages, fonts and icons.
- [ ] Determine AI Act classification and applicable transparency obligations for each feature; test user-facing disclosures and human review.
- [ ] Determine CRA scope, technical file, vulnerability disclosure/contact, support period, updates, reporting obligations and conformity assessment where applicable.
- [ ] Have the legal/security reviewers sign off on evidence; update `release_evidence.json` only with non-sensitive references, reviewer and date.

## 4. Final go/no-go
Run `python scripts/check_commercial_release.py` from the repository root. A green documentary gate is necessary but **not sufficient**: a signed legal and security review is still required. Do not bypass the gate by changing CI or inventing evidence.
