# Trade-Off & Baseline Calculation Worksheet

> Quantify your inputs before committing budget or schedule.

## Inputs
- **Current Baseline Cost (USD):** {{BUYER_INPUT: Dollar amount}}
- **Weekly Hours Consumed:** {{BUYER_INPUT: Hours per week}}
- **Effective Hourly Rate (USD):** {{BUYER_INPUT: Hourly value}}
- **Error / Delay Exposure (USD):** {{BUYER_INPUT: Cost of one mistake}}

## Formula
1. **Monthly Time Cost** = `Weekly Hours * 4.33 * Hourly Rate` = `{{BUYER_INPUT: Result}}`
2. **Total Quarterly Exposure** = `(Monthly Time Cost * 3) + Error Exposure` = `{{BUYER_INPUT: Result}}`

## Decision Rule
- If **Total Quarterly Exposure** exceeds your threshold, prioritize execution immediately.
- If below threshold, log as low-priority backlog.
