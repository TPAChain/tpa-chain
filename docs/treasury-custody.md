# Treasury custody redesign (2026-12-27)

Status: **implemented candidate, isolated chain tests passed; production integration and independent verification pending; not launch-authorized**. No existing key or proof has been deleted. Previous founder-provisioned public candidates are retained as historical review data only; no production funding or new signing requests are authorized using them.

## Proposed 3-of-5 model

| Seats | Custody domain |
|---|---|
| Founder | Owner's Ledger |
| Signers 2 and 3 | External organization A |
| Signers 4 and 5 | External organization B |

Five keys, **three organizational control domains**, not five independent organizations. Use distinct key material per seat and per vault. The four external seats require two different organizations, with independent hardware custody, verified distinct personnel and isolated recovery procedures. Neither single organization can spend alone. Any three valid keys may spend, even without the founder. Loss of an organization's two keys leaves three if the remaining domain and founder are available; losing both organizations blocks spending. This is not a claim of independent validator operation.

## Mandatory release gates

- Written scope, fee terms and liability/exit/continuity arrangements; no compensation or provider is approved yet.
- External custodians generate keys exclusively themselves. Only public keys, addresses and signed challenge evidence are returned; do not distribute founder-created private material for independent production custody.
- Confirm identity, key/address parity, distinct keys and real control, including all four vaults (community, treasury, validator reserve, liquidity).
- Historical ordinary rotation candidate used self-administered SDK group policy accounts. It is superseded by the proposed emergency recovery design below. All 17 isolated-chain checks passed, including rotations in all four vaults, recovery after two missing keys, denied payments, and stable addresses and vesting. See [fixture test evidence](../evidence/custody-rotation-test-20261227.json). Independent audit and production integration remain required.
- Validate 32-byte policy addresses in the read-only RPC, wallet, explorer and exchange interfaces; R4 raw public read-only RPC and Wallet accept canonical 20- and 32-byte addresses; the separate account API wrapper and full signing integration remain to be verified. Confirm signer fee funding without increasing supply, actual Ledger group-message signing and operational recovery. The fixture did not test those interfaces.
- Three current members can vote to spend unlocked funds or change the group or its policy. No founder veto; losing three keys may make recovery impossible. This uses group votes, not classic static multisig replacement.
- Regenerate recipient addresses, review manifests, exact production Genesis and signed review packages only after gates are met. Old review hashes and packages stay historical. Do not start Mainnet from them.
- Independent audit, legal assessment, independent validator infrastructure and explicit launch authorization remain separate gates.

Token allocations, founder cliff/vesting and liquidity schedule remain unchanged. No live service, validator, testnet, public RPC or deployed website changed by this local implementation.


## Emergency recovery candidate (2026-12-27)
Each vault has a distinct 3-of-5 primary group and separate 3-of-5 recovery group, with independent cold keys and 14-day minimum execution from proposal submission (28-day voting period). Native group credentials retain vault addresses; four narrowly scoped authz grants preserve primary rotation. Recovery accounts have no funds or direct spending authority. The consensus guard restricts group messages and equal-weight membership; no direct spend delegation or policy/admin changes. The isolated upgraded binary (CometBFT 0.38.27, Go 1.26.12) passed 26 checks, including recovery from three unavailable primary keys in every vault, lock preservation and attack-denial tests. [Evidence](../evidence/custody-upgraded-test-20261227.json). Test used a 15-second timelock, no production keys or live services. Recovery guardians are NOT enrolled; loss of three recovery keys may prevent recovery, and three collaborating guardians can reassign the primary quorum after the delay. Independent monitoring, provider enrollment, Genesis/RPC/wallet and multi-node release testing remain mandatory. No launch authorized.

## 2026-12-28 — R5B verification
See [internal verification matrix](production-readiness-verification.md), [live R5B migration and recovery](testnet-recovery-20261230.md) and [current application scope](application-status-20270102.md). R5B is live on testnet since the migration at block 82997 and verified recovery on 30 December. Independent audit, signed production genesis and native mainnet remain pending.
