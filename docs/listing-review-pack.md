# TPA Chain - technical listing pre-review
Prepared 2026-12-26; verification status updated 2026-12-28. For early technical due diligence, not a declaration of mainnet availability or exchange acceptance.

## Asset profile
- TPA Chain (Trading Pro Analytic): native Cosmos SDK chain development project. Historical pinned SDK 0.50.14; hosted R2 release, staged R5B candidate SDK 0.53.9 / CometBFT 0.38.27.
- TPA; utpa; six decimals; account prefix tpa; validator operator prefix tpavaloper. No token contract address.
- Hosted chain tpa-testnet-1; genesis SHA-256 1be1c7a80192bcd191c8854e93c9d86db20699a9628a479d52809d6ae0c5436a. Worthless testnet funds.
- Mainnet chain ID/genesis hash, release date and production RPC not finalized/activated.
- Approved proposed genesis 100,000,000 TPA: community 40%, founder 20%, treasury/development 20%, validator reserve 15%, liquidity 5%. Founder 12-month cliff then 36-month linear vesting. Target zero scheduled inflation; not an immutable supply cap. Production issuance, vesting and controls unverified.
- Four live voting validators across two providers (Contabo and HOSTKEY Netherlands), each with a distinct consensus key. All four signed block 44065; four independently queried RPC views agreed on a finalized block. [Four-validator evidence](../evidence/four-validator-verification-20261226.json). One project operates all nodes; the historical imbalance has been corrected; on 28 December all four had equal voting power (25,750 each), but two validators share each host. A separate non-voting full node serves the dedicated rate-limited read-only HTTPS RPC and selected REST at https://tpachain.com/rpc/testnet/. No public raw ports, gRPC or production RPC.
- Real trading, exchange custody integration, liquidity and TPA market price not verified. Independent audit and legal review outstanding.

## Resources
Site https://tpachain.com/ ; explorer https://tpachain.com/explorer/ ; developers https://tpachain.com/developers/ ; wallet https://tpachain.com/wallet/ ; whitepaper https://tpachain.com/whitepaper.pdf ; source https://github.com/tomi-bot-ai/tpa-chain
[API](api.md), [architecture](architecture.md), [build](build-and-node.md), [tokenomics](tokenomics.md), [security](security.md), [RPC operations](rpc-operations.md), [testnet genesis](../testnet/genesis.json), [integration evidence](../evidence/live-integration-20261226.json), [historical testnet transfer evidence](../evidence/live-exchange-verification-20261226.json).

## Exchange integration
Use exact integer utpa amounts; validate chain, trusted checkpoint, transaction hash, success, exact recipient, native MsgSend amount, memo and inclusion. Multi-RPC agreement is not independent light-client verification. Never credit solely from this reference. Testnet withdrawal rehearsal constructs unsigned messages and checks authorization/idempotency against historical testnet evidence. No new broadcast, signer, ledger credit or real settlement. Test durable idempotent ledger, trusted verification, isolated signing, withdrawal authorization, fee/memo policy, finality and incident handling before production.

## Open release gates
Treasury custody redesign (2026-12-27): proposed 3-of-5 seats across three organizational control domains. External providers not yet enrolled; previous public candidate addresses are retained for historical review only. The SDK group-based rotation candidate passed 17 isolated-chain checks, including all four vaults and vesting preservation ([evidence](../evidence/custody-rotation-test-20261227.json)); actual custodian onboarding, production Genesis integration, 32-byte account/RPC compatibility, fee funding, and independent review remain mandatory before production funding. See [treasury custody](treasury-custody.md).

Final signed production genesis and release; verified vesting/authority and supply controls; independent validator quorum across fault domains; redundant synchronized public production RPC with DDoS mitigation and on-call alerts; independent security review; applicable legal/regulatory and exchange onboarding documentation; tested custody deposit/withdrawal integration and liquidity. Do not represent these as complete.

## Official application entry points (verified 2026-12-26)
- Binance: https://www.binance.com/en-GB/support/faq/how-to-get-your-coin-listed-on-binance-com-053e4bdc48364343b863d1833618d8ba
- Kraken: https://www.kraken.com/get-listed
- Coinbase: https://www.coinbase.com/assethub

Issuer identity and approved contacts must be supplied by the project owner through official processes. No application submitted or approval implied. Refresh live evidence before submitting.


Historical 2026-12-27 isolated candidate update (superseded by the live R2 and staged R5B records below): the isolated emergency recovery and consensus-guard candidate using CometBFT 0.38.27/Go 1.26.12 passed 26 integration checks. See [custody design](treasury-custody.md) and [isolated evidence](../evidence/custody-upgraded-test-20261227.json). No deployment, production Genesis, independent audit or launch approval. The public testnet RPC was observed to use CometBFT 0.38.12 at height 58145 with four equal voting powers (25% each); shared host risks remain. Coordinated node upgrade and all remaining release gates are required.

## 2026-12-28 — R5B verification
See [Internal production-readiness checklist and verification matrix](production-readiness-verification.md) for the observed live R2 state, deployed R4 wallet/RPC fixes, qualified security checks, staged R5B test evidence and explicit outstanding release gates. Full four-node scheduled R5B migration rehearsal passed. Testnet proposal #1 in voting with 4/4 YES votes; activation height 82997 conditional on governance approval. R5B is not yet deployed to live validators; independent audit, signed genesis and mainnet remain pending. [Scheduling evidence](../evidence/r5b-scheduled-upgrade-20261228.json).
