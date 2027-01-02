# TPA Chain - Trading Pro Analytic

TPA Chain is a native-asset blockchain development project built from the Cosmos SDK SimApp reference application, with CometBFT consensus. This repository contains the project-specific source patch, pinned upstream source, exact public testnet genesis, developer documentation, integration examples and reproducible verification evidence.

**Current release status: hosted TPA testnet, not native TPA mainnet.** R5B migrated at height 82997 and recovered on 30 December. Wallet Pro, Wallet Watch, market scanner and supported ChangeNOW crypto orders are public. No real TPA issuance, exchange listing, fiat payout, funded partner swap completion or commission payout is verified.

## Network
- Chain ID: `tpa-testnet-1`
- Native denomination: `utpa` (1 TPA = 1,000,000 utpa)
- Account prefix: `tpa`; validator prefix: `tpavaloper`
- Historical pinned R2 source: Cosmos SDK v0.50.14. Live R5B release label 0.53.9-tpa-r5b; compiled CometBFT v0.38.27 (RPC reports 0.38.26). [Live migration evidence](evidence/live-r5b-recovery-20261230.json); [R5B source delta](source/tpa-chain-r5b.patch).
- Four active validators across two VPS/providers (two per host, common operator), each 25,750 voting power at the 28 December observation. Independent host and operator quorum is a mainnet release gate. [Historical four-validator evidence](evidence/four-validator-verification-20261226.json).
- Hosted testnet genesis SHA-256: `1be1c7a80192bcd191c8854e93c9d86db20699a9628a479d52809d6ae0c5436a`.

| Resource | Location |
|---|---|
| Website | https://tpachain.com/ |
| Live network | https://tpachain.com/network/ |
| Explorer | https://tpachain.com/explorer/ |
| Developer portal | https://tpachain.com/developers/ |
| Public documentation | https://tpachain.com/documentation/ |
| Privacy policy | https://tpachain.com/privacy/ |
| Risk disclosure | https://tpachain.com/risk/ |
| Live public status | https://tpachain.com/api/testnet/status |
| Dedicated testnet RPC (read-only HTTPS) | https://tpachain.com/rpc/testnet/status |
| Wallet | https://tpachain.com/wallet/ |
| Whitepaper (v0.7, updated 2 Jan 2027) | [HTML](https://tpachain.com/whitepaper/) · [PDF](https://tpachain.com/whitepaper.pdf) · [repository snapshot](docs/whitepaper/README.md) |

## Official project channels

TPA Chain's official project repository is maintained under the [TPAChain organization](https://github.com/TPAChain). The official project website is https://tpachain.com and the public project contact is support@trading-pro-analytic.com. Use these channels for technical, security and partnership enquiries; unrelated personal repositories are not official TPA Chain resources.

- [X - @Tradingproapp](https://x.com/Tradingproapp)
- [Telegram - TPA Chain](https://t.me/TPAChain)
- [GitHub - TPAChain/tpa-chain](https://github.com/TPAChain/tpa-chain)

## Current applications
- [Wallet Pro](https://tpachain.com/wallet/) and [self-custody vault](https://tpachain.com/wallet/vault/): Wallet Pro has an encrypted local self-custody vault, connected-account discovery on 24 EVM networks plus BTC/SOL, fiat portfolio values, native BTC/SOL and selected EVM signing paths. Token discovery is provider-dependent and broader signing remains pending. No funded transfer was independently verified.
- [Market scanner](https://tpachain.com/market/): live CoinLore data, up to 30 candidates, daily charts, browser-local watchlist and alerts.
- ChangeNOW live quotes, validated supported-pair orders, memo/tag and tracking; catalog observed at 503 tickers, 601 asset-network entries and 62 networks. Authenticated owner-only history and 15-minute reconciliation are active; provider-reported finished-order commissions are tracked separately from credited profit and payouts. No funded completion or payout verified. [Reconciliation scope](docs/partner-reconciliation.md).
- [Current release evidence](evidence/current-web-release-20270102.json), [earlier release evidence](evidence/release-status-20270102.json), [application scope](docs/application-status-20270102.md), [source snapshot](source/web-20270102/README.md), [roadmap](https://tpachain.com/launch/).

## Documentation
- [Internal production-readiness checklist and verification matrix](docs/production-readiness-verification.md)
- [R5B public verification evidence](evidence/preproduction-r5b-verification-20261228.json)
- [R5B full four-validator rehearsal and scheduled testnet upgrade](evidence/r5b-scheduled-upgrade-20261228.json)
- [Architecture and source provenance](docs/architecture.md)
- [Build and node operator guide](docs/build-and-node.md)
- [Public API reference](docs/api.md)
- [Machine-readable OpenAPI specification](docs/openapi.json)
- [Native asset and tokenomics](docs/tokenomics.md)
- [Network operations and release gates](docs/operations.md)
- [Security model](docs/security.md)
- [Testing and verification](docs/testing.md)
- [Exchange integration and listing readiness](docs/listing.md)
- [Public testnet genesis](testnet/genesis.json)
- [Developer smoke test](scripts/smoke-api.cjs)
- [Source patch and upstream license](source/UPSTREAM.md)

- [Hosted RPC operations and recovery](docs/rpc-operations.md)
- [Real spot quote integration](docs/market-integration.md)
- [Exchange technical pre-review package](docs/listing-review-pack.md)
- [Live testnet transfer verification](evidence/live-exchange-verification-20261226.json)
- [Unsigned withdrawal rehearsal](evidence/withdrawal-rehearsal-20261226.json)

## Quick start
Run `node scripts/smoke-api.cjs` using Node.js 20+ to verify live read-only integrations. To build a local daemon on Linux with Git and Go 1.23.12, follow [the build guide](docs/build-and-node.md). The current hosted testnet is not open for joining through public P2P; build a distinct local test network instead.

Refer to [SECURITY.md](SECURITY.md) for vulnerability reports. Upstream license is preserved. Licensing of TPA-specific documentation/contributions is pending owner approval.

Public testnet documentation is published in this repository. The [versioned pre-release](https://github.com/TPAChain/tpa-chain/releases/tag/v0.1.0-testnet-docs) is a reproducible documentation snapshot, not a mainnet launch. Mainnet deployment remains a separate decision.
