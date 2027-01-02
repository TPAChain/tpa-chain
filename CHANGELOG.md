# Changelog

## 2027-01-02 - public documentation and legal transparency (R19)
- Added public verification summary and dedicated documentation page; distinguished live reads, internal tests and remaining release gates.
- Updated privacy and risk notices for external wallet, blockchain and partner processing, including current individual operator contact, outstanding legal details and user rights.
- Harmonized cards and typography across public applications; no transaction logic or release status changed.

## 2027-01-02 - current wallet, roadmap and whitepaper v0.7
- Wallet Pro has an encrypted local self-custody vault, connected-account discovery on 24 EVM networks plus BTC/SOL, fiat portfolio values, native BTC/SOL and selected EVM signing paths. Token discovery is provider-dependent and broader signing remains pending. No funded transfer was independently verified.
- ChangeNOW live quotes, validated supported-pair orders, memo/tag and tracking; catalog observed at 503 tickers, 601 asset-network entries and 62 networks. Authenticated owner-only history and 15-minute reconciliation are active; provider-reported finished-order commissions are tracked separately from credited profit and payouts. No funded completion or payout verified.
- Reworked official social cards, developer links and footer; synchronized website, documentation and source snapshot.

## 2027-01-02 - social channels and reconciliation
- Official X, Telegram and GitHub links published on website, roadmap, developer/support pages and whitepaper.
- Owner-only ChangeNOW transaction reconciliation timer installed (15 minutes); authenticated history blocked by HTTP 401 on standard key. Private API credential enrollment pending, no financial amounts inferred or payout executed.


## 2027-01-02 - application and documentation synchronization
- R5B live migration at 82997 and recovery verified 30 Dec; four signatures and unchanged test supply.
- Wallet Pro R4a released: own encrypted vault, create/restore/backup, lock, seven live EVM balances, external wallet connection and integrated swap address selection. Signing/broadcast fixtures only; no real funds moved.
- Market scanner R1 live: CoinLore market data, daily charts, watchlist and local alerts.
- ChangeNOW crypto order workflow live for validated pairs, unfunded order/status verified; actual completed swaps and commission payout not verified.
- Whitepaper v0.6 and public progress/metadata synchronized. Native mainnet, final genesis, audit, legal review, fiat payout and card issuance pending.

## Hosted testnet candidate - 2026-12-24
- Hosted two validators and verified both signing a matching block on one VPS.
- Public read-only Explorer and API; live status with two-RPC cross-check and read fallback.
- Event-derived transaction amounts/fees, recent indexed account activity, current network staking and account delegations/rewards.
- Wallet receive-address validation/copy and unsigned testnet message drafts with spendable-balance check.
- TPA Pay native testnet transfer matching; fiat settlement remains disabled.
- Owner-approved proposed genesis allocations recorded; no production issuance.

## 2026-12-26 - testnet operational pre-review
- Dedicated non-voting testnet RPC node, loopback read edge and monitoring staged on existing host.
- Live public testnet and indicative market quote checks, historic transfer verification and unsigned withdrawal test reference.
- Technical listing pre-review package. Mainnet and public dedicated RPC remain inactive.

## 2026-12-26 ? four-validator hosted testnet
- Registered validators 3 and 4 on HOSTKEY Netherlands; four distinct consensus keys on two VPS.
- Verified block 44065 with all four signatures and matching status/commit views across both providers.
- Updated live website, public API metadata and listing technical pre-review. Independent operator quorum, mainnet and audit remain outstanding.

## 2026-12-28 — R5B verification
- Public Wallet R4 and R3/R4 read-only RPC fixes verified over HTTPS; public HTTP and quote checks passed.
- R5B isolated SDK migration, custody recovery, timeout and quorum tests passed; Linux candidate staged and smoke-tested on both validator hosts.
- Full four-node scheduled migration rehearsal passed; proposal #1 submitted with 4/4 YES votes; conditional activation height 82997. Live migration verification and physical fault-domain separation remain pending.
- [Published scope-limited verification checklist](docs/production-readiness-verification.md) and machine-readable evidence. No independent audit or mainnet launch.
