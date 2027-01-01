# Upstream source and TPA patch

## Live R5B testnet source snapshot

R5B testnet release label 0.53.9-tpa-r5b, upstream Cosmos SDK commit `76c51770122517186c321ff36d34ce9d71cb6545`. [Local source delta](tpa-chain-r5b.patch) includes the tracked code/dependency changes and two new custody/timeout files from the migration worktree. The local Linux candidate SHA-256 is `3d6d34d4a7c9e0149593449842dc994e44c1ef0f31980435fdca0f636450d66e`, matching the recorded running artifact. This is a source snapshot, not a newly reproduced binary build. See [recovery](../docs/testnet-recovery-20261230.md).

## Historical R2 baseline

The TPA daemon is based on https://github.com/cosmos/cosmos-sdk/tree/v0.50.14, exact commit `f2e6295b662fdb27ea33da1296c29588ccdaab42`. The local TPA source commit `46165e2c4a161bb614f866a068c8df3b5ebca4a4` contains the project-specific changes. The canonical source delta is [tpa-chain.patch](tpa-chain.patch). It modifies five files (eight insertions, eight deletions).

The SDK code is distributed under its original license; see [COSMOS-SDK-LICENSE](../licenses/COSMOS-SDK-LICENSE). The upstream tree is not duplicated here; use the pinned build instructions to assemble the full source. No license has been assigned to TPA-specific documentation by this preparation task.
