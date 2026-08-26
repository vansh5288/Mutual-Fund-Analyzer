# Report Source Audit

## Objectives
- Standardize all Annual Report links to ensure NO faked dates or fabricated URLs.
- Track precise financial year boundaries correctly across all fetched records.
- Support gracefully flagging broken URLs.

## Implementation Details
The `scripts/build_report_registry.py` conducts an exhaustive audit of all raw links and processes them into `output/report_registry.csv`.
- **Validation**: Sends a live HTTP HEAD request to determine if the report is valid, a 404, or non-PDF.
- **Date Matching**: Derives exact `FY` explicitly from the provided source column, ensuring 2024 does not arbitrarily get translated to 2025. 

## Report UI
The Streamlit interface now checks the latest FY returned by the Registry and visually flags if it is an older historical record, fulfilling the strict "DO NOT FAKE" directive. 
`ABB` now clearly displays its FY2023-24 URL, preventing user confusion.
