# `vector_bond_escrow` — Anchor program

Escrows Vector **bond tokens** (SPL / Token-2022) for the life of a loan and supports:

| Instruction | Purpose |
|-------------|---------|
| `create_escrow` | Initialize PDA state for a `loan_id`, borrower, lender beneficiary, bond mint. |
| `deposit_bond_token` | Borrower transfers bond into the escrow vault ATA. |
| `repay_and_release` | After repayment, PDA signs a transfer vault → borrower. |
| `liquidate_on_default` | On default, PDA signs vault → **lender** (automatic bond transfer). |

## Build

Requires [Anchor](https://www.anchor-lang.com/) and Rust.

```bash
cd vector-rwa
anchor build
```

Program id in source is a placeholder (`VecBondEscrow1111111111111111111111111111111`). Replace with your deployed keypair and update `declare_id!` + `Anchor.toml`.

## Integration notes

- The **escrow vault ATA** must be created with **owner = PDA** `seeds = [b"escrow", loan_id.to_le_bytes()]`.
- **Default** path: gate `liquidate_on_default` with your oracle, governance, or time-lock (not shown in scaffold).
- **Token-2022**: use `anchor_spl::token_2022` if your bond uses extensions.

## Disclaimer

Prototype for Vector RWA demo — not audited. Not legal or investment advice.
