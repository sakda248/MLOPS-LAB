# Customer Churn dataset

360 **synthetic** customer records generated with a fixed random seed. Binary label `outcome`: **1 = churn**, **0 = retained**.

| Column | Type | Approximate range |
|---|---|---|
| `tenure_months` | integer | 1–60 |
| `monthly_spend` | decimal | 20–120 |
| `support_tickets` | integer | 0–7 |
| `days_since_login` | integer | 0–60 |
| `outcome` | integer | 0/1 |

The target was generated stochastically based on the features. No real customers, accounts, or personal information are included. These examples are only for teaching model pipelines, not for customer decisions.
