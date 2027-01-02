# Public verification summary — 2 January 2027

This public summary is a bounded selection of existing verification records, not a new audit, security certification, legal assessment, or permission to activate mainnet. It omits private operational details, signing material, personal identifiers and unpublished procedures. Test TPA has no monetary value.

## Network and consensus

- Hosted `tpa-testnet-1`: four voting validators were observed across two provider hosts under common operation. Four signatures and matching state were observed.
- R5B migration was applied at block 82,997; recovery and state/supply preservation were verified on 30 December 2026.
- The most recent published editorial read-only snapshot (2 January) recorded block 137,262. This is historical and not a live height.
- Independent operator and host-level failover remain release gates.

## Transfers and explorer

- Native testnet transfers, balances, fees, indexed transaction history and explorer results were verified during historical tests.
- This establishes scoped testnet behavior only, not actual funded external-network settlement or production asset issuance.

## RPC and public endpoints

- Restricted public HTTPS read-only RPC was checked; selected valid and invalid request scenarios, response parsing and route handling were exercised.
- Public page and selected HTTP negative checks were recorded. These are limited checks, not an exhaustive penetration test or availability guarantee.

## Wallet and public balances

- Local encrypted vault, create/restore, lock/disconnect and supported public balance discovery were deployed. Read-only discovery was exercised on 24 EVM networks plus BTC/SOL; coverage can be partial.
- Signing paths for native BTC/SOL and selected EVM assets were implemented and tested in scoped fixtures. Funded external transfers and all possible networks/asset signing paths were not verified.
- ChangeNOW catalog observed at 503 tickers / 601 asset-network entries / 62 networks. Supported orders, quotes and unfunded status tracking were checked. Provider-reported commission reconciliation is active; funded completion and payout not verified.

## Protocol and release rehearsals

- Disposable fixtures exercised migration, recovery, state preservation, key-management controls, component regressions and dependency scans.
- Results were scoped to their tested versions and conditions; no assertion of zero vulnerabilities, production readiness or independent audit.
- Native mainnet, signed final genesis, independent validator fault domains, independent audit and legal review, funded end-to-end financial verification, fiat/card integration and listing remain open.

## Public resources

- [Live network](https://tpachain.com/network/)
- [Explorer](https://tpachain.com/explorer/)
- [Launch roadmap](https://tpachain.com/launch/)
- [Whitepaper](https://tpachain.com/whitepaper/)
- [Risk disclosure](https://tpachain.com/risk/)
- [Privacy policy](https://tpachain.com/privacy/)
