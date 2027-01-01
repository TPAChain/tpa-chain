# Security model

- Consensus keys, wallet secrets, mnemonics, private SSH keys, server credentials, keyring state, private validator state, logs containing sensitive content and host deployment configuration must never enter this repository.
- The hosted testnet daemon's RPC and P2P bind to loopback. A restricted, authenticated, read-only bridge permits only fixed status/block/transaction/account/history/staking/delegation queries. Public HTTPS endpoints validate parameters, have timeouts, rate/concurrency limits and fail closed on stale status.
- Both RPCs are probed and a common finalized block compared when possible; a single healthy RPC is reported explicitly. A shared VPS is a single failure domain.
- Browser data is rendered as text, not trusted markup. Public-address operations do not request keys or seeds. The wallet's unsigned draft is not a signed transaction.
- Test keyrings are for disposable test funds only. Production signing and recovery require separate audited key-management controls.
- Never clone a live validator's signing key or reset its signing state. Validate every release and genesis before startup.
- The current SDK SimApp-based candidate is not independently audited or a production security certification.

- Mainnet treasury custody is under redesign: 3-of-5 keys across three organizational control domains, not five independent organizations. Old candidates are historical; new external custody and independent review of the tested quorum-controlled SDK group candidate are mandatory before funding. The isolated chain passed 17 checks; no production keys used and no live services changed. See [treasury custody redesign](treasury-custody.md).

See [SECURITY.md](../SECURITY.md) for reporting.


Historical 2026-12-27 isolated candidate update (superseded by the live R2 and staged R5B records below): the isolated emergency recovery and consensus-guard candidate using CometBFT 0.38.27/Go 1.26.12 passed 26 integration checks. See [custody design](treasury-custody.md) and [isolated evidence](../evidence/custody-upgraded-test-20261227.json). No deployment, production Genesis, independent audit or launch approval. The public testnet RPC was observed to use CometBFT 0.38.12 at height 58145 with four equal voting powers (25% each); shared host risks remain. Coordinated node upgrade and all remaining release gates are required.

## 2026-12-28 — R5B verification
See [internal verification matrix](production-readiness-verification.md), [live R5B migration and recovery](testnet-recovery-20261230.md) and [current application scope](application-status-20270102.md). R5B is live on testnet since the migration at block 82997 and verified recovery on 30 December. Independent audit, signed production genesis and native mainnet remain pending.
