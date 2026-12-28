# Native asset and owner-approved tokenomics

Native asset: TPA, base denomination utpa with six decimal places. No smart-contract address applies to a native coin.

## Proposed production genesis allocation (owner approved; not issued)

| Allocation | TPA | Share |
|---|---:|---:|
| Community | 40,000,000 | 40% |
| Founder | 20,000,000 | 20% |
| Treasury including development | 20,000,000 | 20% |
| Validator reserve | 15,000,000 | 15% |
| Liquidity | 5,000,000 | 5% |
| **Total proposed genesis** | **100,000,000** | **100%** |

Founder vesting: 12 calendar months cliff, then linear release over 36 calendar months. Scheduled inflation target: zero. An immutable maximum supply is not guaranteed by the current candidate.

The approved allocation is not a production genesis allocation transaction. Mainnet addresses, vesting account encoding, authority, governance, fee and mint controls require independent verification before issuance. The [treasury custody redesign](treasury-custody.md) retains the allocation and vesting schedules but holds production funding pending external signer enrollment and reviewed key rotation.

Hosted testnet: initial 1,000,000 worthless test TPA, separate from production allocation. The live staking API returns current testnet supply and bonded tokens. Testnet allocations and rewards are not circulating production coins, token prices or investment returns.


Historical 2026-12-27 isolated candidate update (superseded by the live R2 and staged R5B records below): the isolated emergency recovery and consensus-guard candidate using CometBFT 0.38.27/Go 1.26.12 passed 26 integration checks. See [custody design](treasury-custody.md) and [isolated evidence](../evidence/custody-upgraded-test-20261227.json). No deployment, production Genesis, independent audit or launch approval. The public testnet RPC was observed to use CometBFT 0.38.12 at height 58145 with four equal voting powers (25% each); shared host risks remain. Coordinated node upgrade and all remaining release gates are required.

## 2026-12-28 — R5B verification
See [Internal production-readiness checklist and verification matrix](production-readiness-verification.md) for the observed live R2 state, deployed R4 wallet/RPC fixes, qualified security checks, staged R5B test evidence and explicit outstanding release gates. R5B is not deployed to live validators; independent audit, signed genesis and mainnet remain pending.
