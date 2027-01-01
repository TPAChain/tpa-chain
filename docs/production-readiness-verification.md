# Internal production-readiness verification — 28 December 2026

**MAINNET HOLD.** This is a public, scope-limited record of internal security review, remediation and verified testnet operations (R1–R5B). It is not an independent auditor's opinion, certification, legal assessment, or confirmation of exchange listing. No production funds, launch authorization or production key signing was used in the fixtures. Raw private logs, addresses linked to individuals, credentials, and key material are not published.

## Update - 2 January 2027

The table remains the historical 28 December matrix. R5B live verification is now complete (see [recovery](testnet-recovery-20261230.md)); five original areas remain open. New application scope is recorded in [current application status](application-status-20270102.md), not an independent audit.

## Release checklist

- [x] Hosted testnet with four active equal-power validators, read-only public HTTPS RPC and Explorer.
- [x] R4 public Wallet patch published and verified over HTTPS.
- [x] Live indicative market quote read and public HTTP rejection checks.
- [x] R5B candidate built, dependency scan and isolated custody, timeout, migration and failover rehearsals run.
- [x] Isolated Linux R5B tests on both current validator VPS passed; candidate staged, not installed as live validator.
- [x] Complete four-validator scheduled SDK migration rehearsal (full isolated migration passed; historical state and supply preserved).
- [x] Deploy R5B to existing testnet and verify final state (applied 82997, recovery verified 30 December).
- [ ] Four independent physical failure domains and verified independent operators; host-level failover exercise.
- [ ] External production signer/guardian enrollment, final signed production Genesis and final release hash.
- [ ] Independent security audit, legal review, production integrations, mainnet authorization and exchange listing.

Historical observation (28 December): the public testnet was observed at height 64057 with four voting powers of 25,750 each, a non-voting RPC node and runtime CometBFT status metadata 0.38.26. The daemon release label is 0.1.0-security-remediation-r2. The R5B candidate is Cosmos SDK 0.53.9 / CometBFT 0.38.27 and remains staged. SDK 0.53 is a security-maintenance bridge, not a claim of full current upstream support. The current architecture has two equal-power validators per host; either host failing removes 50% of the voting power and halts finalization. Separate hosts and independent operation are a planned mainnet release gate.

## Scope and results

DEPLOYED_VERIFIED and LIVE_TESTNET_VERIFIED mean the particular change or behavior was checked in the hosted testnet/public deployment. ISOLATED_PASS means a disposable fixture passed, not real financial operation. QUALIFIED_PASS is restricted to the noted conditions. INCOMPLETE_PAUSED and PENDING are not passes.

| ID | Area | Status | Evidence / limitation |
|---|---|---|---|
| NET-01 | Hosted testnet and non-voting RPC | DEPLOYED_VERIFIED | Four voting processes, one non-voting full node; R2 live release; latest observed height 64057, four equal votes of 25750. |
| NET-02 | Historical transfer / Explorer / staking reads | LIVE_TESTNET_VERIFIED | Native test transfers and matching history, fees, balances, staking and indexed activity; test assets only. |
| RPC-01 | Read-only HTTPS / edge guards R3-R4 | DEPLOYED_VERIFIED | 7 unittest groups including 500 valid address routes, 10000 randomized paths, 500 valid spendable routes and 2000 malformed spendable routes; loopback/HTTPS retest. |
| RPC-02 | Public HTTP negative checks | DEPLOYED_VERIFIED | 8/8 cases on 28 Dec, including one successful Wallet GET, seven denials for unsupported HTTP methods, unexpected parameters, dotfiles and private backup path. |
| WAL-01 | Public Wallet R4 | DEPLOYED_VERIFIED | 8 browser fixture scenarios; public HTML cache revision and two JS SHA-256 hashes verified through HTTPS. |
| WAL-02 | Local Wallet async cancellation and reveal protection | ISOLATED_PASS | Two reproduced race scenarios fixed and retested; local source and bundle, not a full public/mainnet signing audit. |
| ADM-01 | Local Admin session / CSRF / permissions | ISOLATED_PASS | 8 checks including revoked session and concurrent password change; isolated state. |
| WEB-01 | Private website request target regression | ISOLATED_PASS | 4 malformed request denials plus healthy request; patched local preview, not a live production pentest. |
| WEB-02 | Public web / TLS / server controls | DEPLOYED_VERIFIED | 8 public page responses, selected security headers; WWW nginx configuration checked, firewall active and SSH key-only verified; not all API paths. |
| CMP-01 | Eight component regression suites | ISOLATED_PASS | Pay, BTC/SOL, Ledger fixture, account policy, multicurrency revenue, RPC gateway, exchange deposit verifier and withdrawal rehearsal each exited 0. |
| PAY-01 | Market quote | LIVE_READ_ONLY_VERIFIED | Kraken SOL-to-USDC indicative bid/ask estimate verified; no live swap, payout or fees executed. |
| EX-01 | Deposit proof transport, parsing and fuzzing | ISOLATED_PASS | 10 initial and 10 additional denial cases, round trip, stale tip rejection, 4 seeds; 226333 fuzz inputs in 20 s. |
| EX-02 | Exchange deposit and withdrawal rehearsal | ISOLATED_PASS | 18 deposit and 15 withdrawal scenarios; no automated credit or real transfer. |
| LED-01 | Ledger and account policy | ISOLATED_PASS | 16+ account/vesting/read-only assertions, 4 emulated signature controls; physical mainnet hardware signing not verified. |
| CUST-01 | Historical ordinary rotation | ISOLATED_PASS_HISTORICAL | 17 checks on superseded design; earlier emergency fixture 21 checks included discovery of an authorization defect, not a clean security PASS. |
| CUST-02 | R5B emergency recovery / guard | ISOLATED_PASS | 26/26 checks on final R5B candidate; recovery of three absent primary keys in all four vaults with distinct recovery quorum and vesting preservation. |
| CUST-03 | Genesis enrollment / release gates | ISOLATED_PASS | 40 disposable proof signatures, 7 negative proof cases, 5 topology cases; final production keys and signatures not enrolled. |
| SDK-01 | SDK 0.50 to 0.53.9 scheduled migration | ISOLATED_PASS | One-validator coordinated governance-approved migration, historical state and supply preserved, test transfer after migration. |
| SDK-02 | Four-node R5B quorum failure and recovery | ISOLATED_PASS | One node unavailable: height 15 to 19; two unavailable: height 19 to 19; restored quorum reached 23. |
| SDK-03 | TPA timeout and upstream compatibility | QUALIFIED_PASS | Final R5B timeout regression passed (8 subcases and parent); earlier 11/11 upstream package checks only in compatibility copy, not full original TPA-prefix suite. |
| SDK-04 | R5B Linux staging on both validator hosts | STAGED_VERIFIED | 2/2 isolated Linux smokes produced blocks and committed a test transfer; exact SHA-256 checked, disposable homes removed; live validator services unchanged. |
| DEP-01 | R5B Go dependency scan | QUALIFIED_PASS | 24 initial unique advisories reduced to one module-level GO-2025-3442; vendor fixes 0.38 branch from 0.38.17, candidate uses 0.38.27. No symbol-level findings in recorded scans, not zero vulnerabilities. |
| DEP-02 | Wallet dependency scan | SCAN_PASS | npm audit recorded zero known advisories 27 Dec; not proof of security. |
| SEC-01 | Secret pattern scan | QUALIFIED_PASS | Selected public snapshot/repository files and historical revisions checked; no selected pattern hits. Scope-limited, not exhaustive. |
| INF-01 | Validator SSH/firewall hardening | DEPLOYED_VERIFIED | Key-only SSH and restrictive firewall verified on both VPS; host failure tolerance remains open. |
| SDK-05 | Four-node scheduled SDK migration | ISOLATED_PASS | Full four-validator isolated scheduled migration passed: governance-approved height 160, four old nodes halted, R5B resumed at block 165 with matching hashes and historical anchor, unchanged supply and four equal validators. No production keys used. |
| SDK-06 | R5B live testnet migration | LIVE_TESTNET_VERIFIED | Proposal #1 applied at 82997; matching historical and post-upgrade block/state, four signatures and preserved supply verified 30 December. |
| INF-02 | Whole-host failure tolerance | PENDING | Two voting nodes per host: loss of either host removes 50% of power and halts finalization. Four separate VPS planned before mainnet. |
| GEN-01 | Final production genesis and external custody | PENDING | 100m proposed allocation approved; 0 verified new external custody seats/guardians at recorded enrollment gate; exact signed genesis and real gentx ceremony pending. |
| SEC-02 | Independent security audit / legal review | PENDING | No independent audit or legal conclusion; final release must be evaluated. |
| FIN-01 | Production signing, payment, deposit/withdrawal and swap | PENDING | No real financial execution, licensed integrations, exchange credit or production market; partner/compliance and end-to-end integration gates open. |
| REL-01 | Mainnet and exchange listing | PENDING | No mainnet, no live coin issuance, no listing approval. Explicit launch authorization required. |

## Verification artifacts

- [Machine-readable complete verification matrix](../evidence/internal-security-test-matrix-20261228.json)
- [R5B deployment and fixture summary](../evidence/preproduction-r5b-verification-20261228.json)
- [Historical treasury fixture evidence](../evidence/custody-upgraded-test-20261227.json)
- [Public Launch roadmap](https://tpachain.com/launch/)
- [Public Developers portal](https://tpachain.com/developers/)

## Review method and external release requirements

Internal methods: manual code and permission review, controlled negative and integration tests, state preservation, quorum simulations, parser fuzzing, dependency scanning, HTTP configuration checks, regression and selected deployment hash verification. The scope is informed by [Cosmos Security](https://github.com/cosmos/security), [Cosmos SDK audits](https://docs.cosmos.network/sdk/latest/security/audits), [OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/), [WSTG](https://owasp.org/www-project-web-security-testing-guide/) and [API Security](https://owasp.org/www-project-api-security/). See the [CometBFT advisory](https://github.com/cometbft/cometbft/security/advisories/GHSA-22qq-3xwm-r5x4) for the module-level scanner qualification. No claim is made that this exactly duplicates the undisclosed procedures of an external auditor.

A frozen production build and signed genesis, actual custody operators, independent fault domains and redundant RPC, end-to-end financial integrations, broader fuzz and invariant tests, load/backup recovery exercises, physical signing devices and independent security and legal reviews remain release gates. No public production TPA trading or exchange approval is claimed.

### R5B scheduled upgrade — 28 December follow-up

Historical scheduling record: proposal #1 obtained 4/4 YES; applied at height 82997. Live recovery verified on 30 December. See [recovery](testnet-recovery-20261230.md).

[Full four-node rehearsal and live scheduling evidence](../evidence/r5b-scheduled-upgrade-20261228.json). Actual activation is not yet verified. Financial operations remain disabled until independent audit and legal review, followed by explicit authorization. No mainnet change.
