# Power BI implementation guide

Import web/public/data/transactions.csv after training into a table named Transactions. Keep source_id/customer_id/terminal_id as text, occurred_at as datetime, amount_minor as whole number, is_fraud as whole number and score as decimal. Create a Date table spanning March 15–31, 2025, add a date-only transaction column, and relate Date[Date] one-to-many to that column. Mark Date as the date table.

Create each measure from measures.dax separately (the file is a reference, not a single expression). Build cards for transaction count, value, fraud labels, exposure; a daily volume/label line chart; a risk histogram; and a detail table with customer/date slicers. Label every currency visual SMU. Data covers the entire test holdout, not the full raw dataset.

Use the React policy lab for daily capacity-constrained economics; a naive Power BI score filter does not replicate top-k-per-day selection. No PBIX has been created or validated in this macOS environment. These are compatible data exports, DAX definitions and a reproducible report specification, not a claimed working Power BI file.
