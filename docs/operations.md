# Network operations and production release gates

## Current deployment
Four active testnet validators run across two VPS at Contabo and HOSTKEY Netherlands (two per host), with unique consensus keys. All four signed block 44065; live cross-host RPC observations have matched a common finalized block. See [four-validator verification](../evidence/four-validator-verification-20261226.json). The project operates all four validators. The historical imbalance has been corrected: all four had 25,750 votes at the 28 December observation. Independent operators and whole-host failure tolerance are not established; either host carries 50% voting power.

For production, configure independent hosts/operators, appropriately distributed voting power, secure key custody, backups, monitoring and incident procedures. HOSTKEY validator services and the read-only observation tunnel are boot-enabled. No raw P2P or RPC is publicly exposed.

## Monitoring
Use live status and verify freshness, chain ID, current height, commit signatures, total signed voting power, and both RPC observations. Never equate an active process with a bonded validator. Read-path RPC fallback was exercised without stopping the chain. This does not establish resilience to host loss or loss of quorum.

## Release gates
1. Freeze and validate production chain ID, genesis digest, denomination, allocations and vesting.
2. Reproduce release binaries and verify license/dependencies and integrity.
3. Deploy independent validators and secure node/peer connectivity; rehearse chain halt/recovery and node replacement without duplicate signatures.
4. Verify transactions, fees, deposits and withdrawals end-to-end in approved staging; verify wallet custody and hardware signing.
5. Complete independent security testing, operational readiness, incident response, required legal review and exchange-specific integration requirements.
6. Publish release hashes and mainnet operator documentation only after approval.

Current state is a staging candidate. No public mainnet or real funds should be accepted through these services.

## 2026-12-28 — R5B verification
See [Internal production-readiness checklist and verification matrix](production-readiness-verification.md) for the observed live R2 state, deployed R4 wallet/RPC fixes, qualified security checks, staged R5B test evidence and explicit outstanding release gates. Full four-node scheduled R5B migration rehearsal passed. Testnet proposal #1 in voting with 4/4 YES votes; activation height 82997 conditional on governance approval. R5B is not yet deployed to live validators; independent audit, signed genesis and mainnet remain pending. [Scheduling evidence](../evidence/r5b-scheduled-upgrade-20261228.json).
