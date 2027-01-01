# Architecture and provenance

## Current hosted implementation (2 January 2027)

R5B testnet release label 0.53.9-tpa-r5b, linked CometBFT v0.38.27, RPC metadata 0.38.26. Four equal-power validators on two providers plus a non-voting read node; recovery after upgrade 82997 verified 30 December. [Current source delta](../source/tpa-chain-r5b.patch) and [recovery evidence](testnet-recovery-20261230.md).

## Historical R2 protocol baseline
The daemon is derived from Cosmos SDK SimApp, not a new consensus algorithm or ERC-20 contract. It uses native SDK bank, staking, distribution, governance and other inherited modules with CometBFT 0.38.12.

| Component | Verified source |
|---|---|
| Upstream tag | Cosmos SDK v0.50.14 |
| Upstream commit | f2e6295b662fdb27ea33da1296c29588ccdaab42 |
| Local TPA source commit | 46165e2c4a161bb614f866a068c8df3b5ebca4a4 |
| Module version label | 0.50.8, replaced by local checked-out source in simapp/go.mod |
| Build toolchain used | Go 1.23.12 |
| CometBFT | v0.38.12 |
| Native denom / prefixes | utpa / tpa, tpavaloper, tpavalcons |

The actual TPA source delta changes five upstream files: application name, CLI command name, account and validator prefixes, and default staking denomination. It does not establish a new independently audited consensus engine. See [source patch](../source/tpa-chain.patch).

## Hosted topology

Four voting processes across Contabo and HOSTKEY Netherlands, two per host and one common operator. Restricted HTTPS query/RPC edge, dedicated non-voting full node, raw ports private. Equal voting power means losing either host may halt finalization. [Live status](https://tpachain.com/network/).

## Service separation
- Explorer: blocks, indexed transactions, event-derived amounts/fees, account reads, recent history.
- Wallet: native testnet read tools, local encrypted external-network vault, public live balances, scoped signing and partner swap order flow; see [current application status](application-status-20270102.md).
- Market: CoinLore scanner, charts, local watchlist and alerts.
- TPA Pay: testnet transfer matching, no payout or credit.
- Native testnet and commercial Trading Pro Analytic applications are separate.
