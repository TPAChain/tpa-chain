# Deployed public web snapshot - 2 January 2027

Selected production HTML, CSS and JavaScript fetched through public HTTPS, plus the synchronized status pages. This is a deployed asset snapshot, not a standalone build; API services, icons and existing dependencies are hosted separately. Generated bundles are included as served. Credentials, private keys, runtime configuration, database/state files and user data are deliberately excluded. See [application scope](../../docs/application-status-20270102.md).

- Wallet R5: live grouped catalog, network-aware swap picker and explicit EVM network selection. See application status for the verified scope and limitations.

- Wallet connector R10 (production): provider deduplication, wallet-specific icons, explicit installation, injected EVM discovery with 17 additional RPC-checked networks, and Solana Wallet Standard discovery. Native transaction authorization remains in the user's wallet. Automated fixtures exercised connector and signing encoding, not funded broadcast or a real extension approval. Other chain adapters and private ChangeNOW reconciliation remain outside this release.

- Wallet Watch R2 (production): Kraken USD spot market catalogue (621 pairs at verification), searchable and sortable; public native balances on 26 verified networks including 24 EVM networks, BTC and SOL; exact ERC-20 and SPL contract/mint lookups; 477 locally catalogued contract candidates (confirm identity before use). No signing or orders. Staking view shows Validator 1–4 by operator address, live bonded state and readable unbonding duration. Testnet gateway remains read-only; delegation broadcast is not enabled.
- Market icon supplement: 64 selected additional logos from cryptocurrency-icons v0.18.1 (CC0-1.0; attribution/license in asset-icons/watch-icons-LICENSE.md). Unidentified assets display ticker initials rather than an unrelated logo.
