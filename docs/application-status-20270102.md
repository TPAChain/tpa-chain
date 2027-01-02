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

## Wallet Pro R6 - 2 January 2027

Live vault and external EVM transfer flows extended with issuer-published token contracts: native USDT on Ethereum and Avalanche C-Chain, native USDC on Ethereum, Base, Polygon, Arbitrum, Optimism and Avalanche C-Chain. Token balance, contract presence, decimals, exact amount, fee funding and explicit destination checks; review and user signing required. Private keys stay in the vault or external signer. External-wallet payment of eligible ChangeNOW orders uses exact asset and network; decimal amounts are checked without floating-point comparison. Live browser tests queried the real mainnet RPCs for all eight token/network combinations, rejected an insufficient-balance request, locked the vault, and fetched a real ChangeNOW quote. No signed or funded transfer, completed exchange, or commission payout was performed or verified. Own-vault BTC/SOL sending, WalletConnect QR, wider token/network signing support, TPA Pay and other previously outstanding milestones remain pending. Sources: https://tether.to/en/supported-protocols/ and https://developers.circle.com/stablecoins/usdc-contract-addresses.

## Wallet Pro R7 - 2 January 2027

Public browser vault adds native Bitcoin and Solana mainnet send, receive and balances using locally derived keys. Bitcoin BIP84 single receive/change address, confirmed UTXOs with funding transaction and outspend verification, selected fee rate, fee bounds, explicit destination/change review and signed transaction verification. Solana native transfers use mainnet genesis, current blockhash, fee, balance, rent and destination checks, verified local signature and RPC preflight. Both require password and user confirmation, broadcast directly to public network endpoints, and display the transaction hash. Restricted vault CSP permits only the new specific RPC endpoints. Real public network data validated for balance, insufficient funds, unsigned BTC UTXO funding/fee/change plan and SOL blockhash/fee plan. No funded transaction was signed or broadcast in verification; actual completion is not confirmed. Wider coin/token coverage, WalletConnect QR, native TPA mainnet, TPA Pay, legal and audit remain pending.

## Wallet Pro R8 - 2 January 2027

Added Binance-Peg USDT and USDC on BNB Smart Chain to the local vault and external-wallet transfer flow using the verified Binance contract addresses and 18-decimal integer amounts. Both contracts were checked with live BSC RPC for code, decimals and balances. Native BTC and SOL remain available through R7 paths. Funded end-to-end transfers and exchange completion remain unverified. The broader catalog is not a list of supported signing networks.
