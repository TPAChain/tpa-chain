# Deployed public web snapshot - 2 January 2027

Selected production HTML, CSS and JavaScript fetched through public HTTPS, plus the synchronized status pages. This is a deployed asset snapshot, not a standalone build; API services, icons and existing dependencies are hosted separately. Generated bundles are included as served. Credentials, private keys, runtime configuration, database/state files and user data are deliberately excluded. See [application scope](../../docs/application-status-20270102.md).

- Wallet R5: live grouped catalog, network-aware swap picker and explicit EVM network selection. See application status for the verified scope and limitations.

- Wallet connector R10 (production): provider deduplication, wallet-specific icons, explicit installation, injected EVM discovery with 17 additional RPC-checked networks, and Solana Wallet Standard discovery. Native transaction authorization remains in the user's wallet. Automated fixtures exercised connector and signing encoding, not funded broadcast or a real extension approval. Other chain adapters and private ChangeNOW reconciliation remain outside this release.

- Wallet Watch R2 (production): Kraken USD spot market catalogue (621 pairs at verification), searchable and sortable; public native balances on 26 verified networks including 24 EVM networks, BTC and SOL; exact ERC-20 and SPL contract/mint lookups; 477 locally catalogued contract candidates (confirm identity before use). No signing or orders. Staking view shows Validator 1–4 by operator address, live bonded state and readable unbonding duration. Testnet gateway remains read-only; delegation broadcast is not enabled.
- Market icon supplement: 64 selected additional logos from cryptocurrency-icons v0.18.1 (CC0-1.0; attribution/license in asset-icons/watch-icons-LICENSE.md). Unidentified assets display ticker initials rather than an unrelated logo.
- R12: shared animated neural-network canvas on public TPA pages (reduced motion respected), market value in USD or selected fiat currency on public balance lookups and wallet portfolio. Native prices use Kraken; exact contract/mint prices use GeckoTerminal; FX uses dated ECB reference rates. Unpriced assets remain unvalued. Verified live USD/NOK token value and NOK/EUR portfolio conversion; no signer or mainnet activation changes.

- R13: session-wide connected-wallet header, silent restoration of previously authorized providers, explicit switch/disconnect, and live address valuation across 24 EVM native assets, indexed Ethereum ERC-20 holdings and selected ERC-20 contracts elsewhere. BTC and SOL native balances only. Partial coverage and unpriced assets are explicitly identified. Browser fixtures verified navigation, reload and disconnect; public network balances queried live. No funded transactions or real extension approvals tested.

- R14: consistent Wallet Watch-inspired visual theme for Market Scanner, Wallet Pro and TPA Pay, responsive layout, real featured market quotes, verified local coin icons with ticker fallback, full-width connected holdings and simplified swap selector artwork. Existing transaction, custody, mainnet and card availability unchanged. Desktop and mobile browser navigation and live CoinLore feed verified.

- R15: provider-verified identity-specific logo catalogue, 288/300 CoinLore assets, 601/602 ChangeNOW network entries and 380 Kraken ticker identities from CoinGecko. 1,061 locally cached PNG/JPEG/WebP/sanitized SVG assets with source provenance in asset-icons/r15-sources.json. Unverified identities retain a ticker fallback. Live quote and read-only market/portfolio endpoints verified; no funded order or transaction executed. TPA native chain remains testnet; card/fiat and independent audit status unchanged.

## R16-R18 and documentation reconciliation (2 January 2027)

Wallet Pro has an encrypted local self-custody vault, connected-account discovery on 24 EVM networks plus BTC/SOL, fiat portfolio values, native BTC/SOL and selected EVM signing paths. Token discovery is provider-dependent and broader signing remains pending. No funded transfer was independently verified.

ChangeNOW live quotes, validated supported-pair orders, memo/tag and tracking; catalog observed at 503 tickers, 601 asset-network entries and 62 networks. Authenticated owner-only history and 15-minute reconciliation are active; provider-reported finished-order commissions are tracked separately from credited profit and payouts. No funded completion or payout verified.

Current native TPA mainnet and TPA Pay launch gates are unchanged.

## R19 public documentation and presentation

Public documentation, privacy and risk disclosures expanded. Shared CSS refines cards, typography and responsive spacing; no transaction logic, key handling or release gate changed.
