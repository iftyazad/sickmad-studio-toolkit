# Ledger format

Enter the approved project limit as `budget_units`. Use nonnegative whole
numbers and a consistent unit. If the provider bills in fractional units, choose
a smaller unit, such as cents, and use it throughout. Job IDs are local to this
ledger. Keep one ledger per provider account.

| State | Required information | Budget treatment |
| --- | --- | --- |
| `draft` | A current maximum quote | Available for an explicit headroom check |
| `submitted` | A quote and a provider job ID | Reserve the quote |
| `uncertain` | A quote and a receipt if one exists | Reserve the quote and resolve before another submission |
| `settled` | Quote and confirmed charge | Count the settled charge |
| `void` | Quote and provider confirmation of no charge | Frees the reserved quote |

Store the quote as `quoted_units` for every state. Use `charged_units` only for
settled jobs. Store a known receipt ID as `provider_job_id` when available.

```sh
python3 scripts/check_ledger.py examples/project-ledger.json --consider insert
```

The sample has ten units left after confirmed spend and held quotes. The
draft quote fits, but a disconnected submission still needs reconciliation.
The checker reads the ledger and reports headroom. It does not contact a
provider, reserve credits remotely, or submit media jobs.
