# ChangeNOW owner reconciliation - 2 January 2027

Existing ChangeNOW exchange order creation and status tracking are live for validated pairs. The partner program attributes supported orders to the configured API account. The actual profit record is controlled by ChangeNOW; do not estimate booked revenue from quoted volume or network fees.

- Owner-only tpa-partner-revenue.timer installed on web VPS; 15-minute schedule. Separate private credential enrolled; authenticated GET /v2/exchanges succeeded. The initial standard-key HTTP 401 is historical. No credited profit or payout confirmed.
- The reconciler queries only a fixed HTTPS GET endpoint. It counts unique provider orders by status, separates finished orders, uses actual amounts only if returned in expected fields, excludes raw addresses and secrets, and fails closed on incomplete or duplicate pagination. Tests are fixtures, not a funded exchange.
- Local private JSON snapshot at /var/lib/tpa-partner-revenue/latest.json; no new database or public reporting endpoint. Owner can view it through authorized SSH. No order, transfer or payout is initiated.
- The report records provider-reported commission amounts for finished orders when supplied; it does not infer credited profit or payout. Reconcile the official ChangeNOW Profit statement with actual credited commission and confirmed withdrawal before recording receipt. No automatic fiat, TPA Pay, card or native mainnet activation.
- Official docs: https://documenter.getpostman.com/view/8180765/SVfTPnM8?version=latest ; https://support.changenow.io/hc/en-us/articles/22686447453596-Integration-Commissions-fees-and-payouts

## Owner credential rotation (if needed)

On the web VPS, as root, run python3 /opt/tpa-partner-revenue/reconcile.py --set-key. Paste private API key at hidden prompt, not in chat, GitHub, or command arguments. Then run systemctl start tpa-partner-revenue.service and inspect the private report. Do not reuse or replace the ordinary exchange API credential. Confirm schema and successful live report before marking accounting active.
