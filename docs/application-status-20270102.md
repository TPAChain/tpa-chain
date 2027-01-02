# Application and network status - 2 January 2027

## In production (scope-limited)

- TPA testnet: R5B upgrade applied at 82997. Recovery verified 30 Dec; 4 active validators on 2 providers, common operator. Public network API verified at height 125488 on 1 Jan 23:45 UTC. Mainnet not live.
- Wallet Pro has an encrypted local self-custody vault, connected-account discovery on 24 EVM networks plus BTC/SOL, fiat portfolio values, native BTC/SOL and selected EVM signing paths. Token discovery is provider-dependent and broader signing remains pending. No funded transfer was independently verified.
- Market R1: 300 CoinLore assets, up to 30 candidates, real daily history, local watchlist and alerts while open. Browser test verified 30 rows and 90 candles. No predictive guarantee.
- ChangeNOW live quotes, validated supported-pair orders, memo/tag and tracking; catalog observed at 503 tickers, 601 asset-network entries and 62 networks. Authenticated owner-only history and 15-minute reconciliation are active; provider-reported finished-order commissions are tracked separately from credited profit and payouts. No funded completion or payout verified.
- Wallet Watch: read-only spot market data, public-address balances across supported networks and verified token contracts; no custody.

## Pending / not independently verified

Native TPA production genesis and mainnet, independent fault domains/operator quorum, external signer enrollment, independent audit and legal review, funded end-to-end swap and commission payout, broader signing coverage and wider wallet connectivity, fiat buy/sell/provider onboarding, TPA Pay real payouts, card issuance, and native TPA listing. The card is a visual preview, not an issued card. No actual transfer of real funds was performed in the internal tests.

[Public evidence](../evidence/release-status-20270102.json) | [Live roadmap](https://tpachain.com/launch/) | [Whitepaper](https://tpachain.com/whitepaper/)

## Partner reconciliation update
Owner-only authenticated transaction history and reconciliation active on a 15-minute schedule. Initial standard-key HTTP 401 was resolved with the enrolled private credential. Commission statements and payout evidence remain separate; no inferred revenue. [Details](partner-reconciliation.md).

## Wallet Pro R5 - 2 January 2027

Public deployment verified: live partner catalog 503 tickers / 600 asset-network entries, plus native TPA testnet. Asset browsing is grouped by ticker; exact provider name and network remain visible in the expanded row. Search, network filter and local favorites are available. The swap picker groups supported assets and requires an explicit network choice; order authorization and direct-network allowlist were not expanded. External EVM discovery supports injected providers, explicit supported-mainnet selection, and disconnect. Browser tests on the deployed URL used a mock provider for BSC switching and disconnect, with no signatures or real transactions. WalletConnect QR, wider signing coverage, real-funded exchange and independent audit remain pending.

## Wallet Pro R6 - 2 January 2027

Live vault and external EVM transfer flows extended with issuer-published token contracts: native USDT on Ethereum and Avalanche C-Chain, native USDC on Ethereum, Base, Polygon, Arbitrum, Optimism and Avalanche C-Chain. Token balance, contract presence, decimals, exact amount, fee funding and explicit destination checks; review and user signing required. Private keys stay in the vault or external signer. External-wallet payment of eligible ChangeNOW orders uses exact asset and network; decimal amounts are checked without floating-point comparison. Live browser tests queried the real mainnet RPCs for all eight token/network combinations, rejected an insufficient-balance request, locked the vault, and fetched a real ChangeNOW quote. No signed or funded transfer, completed exchange, or commission payout was performed or verified. Own-vault BTC/SOL sending, WalletConnect QR, wider token/network signing support, TPA Pay and other previously outstanding milestones remain pending. Sources: https://tether.to/en/supported-protocols/ and https://developers.circle.com/stablecoins/usdc-contract-addresses.

## Wallet Pro R7 - 2 January 2027

Public browser vault adds native Bitcoin and Solana mainnet send, receive and balances using locally derived keys. Bitcoin BIP84 single receive/change address, confirmed UTXOs with funding transaction and outspend verification, selected fee rate, fee bounds, explicit destination/change review and signed transaction verification. Solana native transfers use mainnet genesis, current blockhash, fee, balance, rent and destination checks, verified local signature and RPC preflight. Both require password and user confirmation, broadcast directly to public network endpoints, and display the transaction hash. Restricted vault CSP permits only the new specific RPC endpoints. Real public network data validated for balance, insufficient funds, unsigned BTC UTXO funding/fee/change plan and SOL blockhash/fee plan. No funded transaction was signed or broadcast in verification; actual completion is not confirmed. Wider coin/token coverage, WalletConnect QR, native TPA mainnet, TPA Pay, legal and audit remain pending.

## Wallet Pro R8 - 2 January 2027

Added Binance-Peg USDT and USDC on BNB Smart Chain to the local vault and external-wallet transfer flow using the verified Binance contract addresses and 18-decimal integer amounts. Both contracts were checked with live BSC RPC for code, decimals and balances. Native BTC and SOL remain available through R7 paths. Funded end-to-end transfers and exchange completion remain unverified. The broader catalog is not a list of supported signing networks.

## Current R16-R18 release and editorial alignment

Wallet Pro has an encrypted local self-custody vault, connected-account discovery on 24 EVM networks plus BTC/SOL, fiat portfolio values, native BTC/SOL and selected EVM signing paths. Token discovery is provider-dependent and broader signing remains pending. No funded transfer was independently verified.

ChangeNOW live quotes, validated supported-pair orders, memo/tag and tracking; catalog observed at 503 tickers, 601 asset-network entries and 62 networks. Authenticated owner-only history and 15-minute reconciliation are active; provider-reported finished-order commissions are tracked separately from credited profit and payouts. No funded completion or payout verified.

Official project links and branded navigation, roadmap, footer and whitepaper v0.7 updated; mainnet and TPA Pay remain pending.
