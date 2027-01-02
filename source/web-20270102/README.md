# Deployed public web snapshot - 2 January 2027

Selected production HTML, CSS and JavaScript fetched through public HTTPS, plus the synchronized status pages. This is a deployed asset snapshot, not a standalone build; API services, icons and existing dependencies are hosted separately. Generated bundles are included as served. Credentials, private keys, runtime configuration, database/state files and user data are deliberately excluded. See [application scope](../../docs/application-status-20270102.md).

- Wallet R5: live grouped catalog, network-aware swap picker and explicit EVM network selection. See application status for the verified scope and limitations.

- Wallet connector R10 (production): provider deduplication, wallet-specific icons, explicit installation, injected EVM discovery with 17 additional RPC-checked networks, and Solana Wallet Standard discovery. Native transaction authorization remains in the user's wallet. Automated fixtures exercised connector and signing encoding, not funded broadcast or a real extension approval. Other chain adapters and private ChangeNOW reconciliation remain outside this release.
