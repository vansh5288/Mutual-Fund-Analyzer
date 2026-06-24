# Data Dictionary

## fact_nav
- amfi_code: Mutual fund scheme code
- nav: Net Asset Value
- date: NAV date

## fact_transactions
- investor_id: Unique investor identifier
- transaction_type: SIP/Lumpsum/Redemption
- amount: Transaction amount
- transaction_date: Date of transaction

## fact_performance
- amfi_code: Mutual fund scheme code
- return_1y: One year return
- return_3y: Three year return
- return_5y: Five year return