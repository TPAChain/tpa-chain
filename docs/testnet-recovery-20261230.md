# TPA Chain hosted testnet - R5B recovery and verification (30 December 2026)

Status: **LIVE TESTNET RECOVERED; MAINNET HOLD.** This record supersedes the R5B deployment-pending status in the 28 December internal verification while retaining its historical test results and remaining production gates.

- The planned governance proposal #1 passed and the upgrade was applied at block 82997. An operational outage followed the binary change because old SHA-256 values remained in validator 1 and read-only RPC startup manifests; HTTP status 503 correctly failed closed. 
- The installed and running R5B binary was verified against the approved candidate held locally and staged on both hosts. Only the relevant three integrity manifests were updated after backup. Disconnected peers were restarted orderly. No consensus keys, signing state, genesis, or chain data were reset or altered.
- Both hosted validator VPS and the dedicated non-voting RPC agreed on historical block 63997 and finalized post-upgrade block 83002, including application hashes. All four commit signatures were present at 83002, with 25,750 voting power each. All five nodes reported the upgrade applied at 82997, and unchanged total supply 1,000,000 test TPA.
- At 02:34:46 UTC, public RPC reached block 83023. The public status API, Explorer and Wallet routes returned HTTP 200 in the recovery checks; this is not a new full wallet or payment regression.
- Both migration state files were closed as MIGRATION_VERIFIED after manual verification and previous states preserved. One-time migration timers were disabled; read-only monitors completed successfully.
- Build label 0.53.9-tpa-r5b and linked CometBFT v0.38.27 were verified from the exact running artifact, while RPC metadata reports 0.38.26. SDK metadata reports v0.53.0. This discrepancy is recorded, not hidden; do not identify binary versions solely using RPC metadata.
- Future upgrades must include coordinated validation and atomic update of integrity manifests before service start, and handle the exact compiled version rather than relying solely on advertised metadata. No new production financial execution or independent security assurance is claimed.

Evidence: ../evidence/live-r5b-recovery-20261230.json

Mainnet, four independent physical failure domains, external custody enrollment, final signed production genesis, independently reviewed release and production payments/exchange integration remain outstanding.
