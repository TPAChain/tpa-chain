# Application and network status - 2 January 2027

## In production (scope-limited)

- TPA testnet: R5B upgrade applied at 82997. Recovery verified 30 Dec; 4 active validators on 2 providers, common operator. Public network API verified at height 125488 on 1 Jan 23:45 UTC. Mainnet not live.
- Wallet Pro R4a: 24-word BIP39 create/restore, encrypted browser-local vault and backup, explicit lock, 5-minute automatic lock, explicit external-wallet disconnect. Secrets are not sent to TPA servers. ETH, BSC, Base, Polygon, Arbitrum, Optimism and Avalanche balances checked on real RPC. Own-vault native EVM signing tested without real broadcast. BTC/SOL addresses and external connectors; individual transfer tests used mock wallet providers. TPA derivation is prepared but native mainnet is not active.
- Market R1: 300 CoinLore assets, up to 30 candidates, real daily history, local watchlist and alerts while open. Browser test verified 30 rows and 90 candles. No predictive guarantee.
- ChangeNOW: live catalog and quote, in-site supported-pair order creation, deposit/status workflow, partner attribution. Two unfunded orders verified; no funded completion or revenue receipt confirmed. API credentials held in restricted server storage, not in repository. No TPA customer-fund custody intended.
- Wallet Watch: read-only BTC/ETH/SOL and Ethereum USDC/USDT balance and available history; no custody.

## Pending / not independently verified

Native TPA production genesis and mainnet, independent fault domains/operator quorum, external signer enrollment, independent audit and legal review, funded end-to-end swap and commission payout, own-vault BTC/SOL and token transfers, wider wallet connectivity, fiat buy/sell/provider onboarding, TPA Pay real payouts, card issuance, and native TPA listing. The card is a visual preview, not an issued card. No actual transfer of real funds was performed in the internal tests.

[Public evidence](../evidence/release-status-20270102.json) | [Live roadmap](https://tpachain.com/launch/) | [Whitepaper](https://tpachain.com/whitepaper/)

## Partner reconciliation update
Owner-only timer deployed, 15-minute schedule. Standard API key returned HTTP 401 for the partner history endpoint. Private key enrollment and live reconciliation remain pending. Commission statements and payout evidence are separate; no inferred revenue. [Details](partner-reconciliation.md).

## Wallet Pro R5 - 2 January 2027

Public deployment verified: live partner catalog 503 tickers / 600 asset-network entries, plus native TPA testnet. Asset browsing is grouped by ticker; exact provider name and network remain visible in the expanded row. Search, network filter and local favorites are available. The swap picker groups supported assets and requires an explicit network choice; order authorization and direct-network allowlist were not expanded. External EVM discovery supports injected providers, explicit supported-mainnet selection, and disconnect. Browser tests on the deployed URL used a mock provider for BSC switching and disconnect, with no signatures or real transactions. WalletConnect QR, wider signing coverage, real-funded exchange and independent audit remain pending.
