# Otieno Wholesale Supplies — Order Book Cleaning Pipeline

## Overview

This document describes the cleaning pipeline for the Otieno Wholesale Supplies order book, `otieno_orders_practice.xlsx`, covering August and September 2026. The pipeline audits the source workbook, standardizes the `Orders` worksheet, preserves return transactions for review, and exports a separate cleaned workbook. The original source workbook is not modified.

The `Orders` worksheet is loaded with `skiprows=2`. It contains 185 rows across seven source fields: `Order Date`, `Order No`, `Customer`, `County`, `Product`, `Qty`, and `Unit Price`.

## Cleaning Rules

| Issue | Raw count | Action | Rule |
| --- | ---: | --- | --- |
| Blank rows | 5 | Drop | Remove rows where all columns are empty. |
| Exact duplicate rows | 6 | Drop | Remove exact repeated rows after excluding fully blank rows. |
| County spelling variants | 17 unique nonblank values | Standardize | Map known abbreviations and normalize capitalization and whitespace. |
| Customer names | 29 distinct customers | Anonymize | Replace names in derived files with stable labels (`Customer 001`, `Customer 002`, etc.); do not retain a reverse-lookup mapping. |
| Missing counties | 4 | Fill | Retain the orders and set the county to `Unknown`. |
| Unit prices stored as text | 57 | Convert | Remove `KES` and comma separators, then convert prices to numeric values. |
| Negative quantities | 3 | Flag | Retain return rows and set `Return_Flag` to `RETURN_REVIEW`. |

Non-return rows receive `Return_Flag` = `NORMAL`. Known county mappings include `nrb` to `Nairobi`, `msa` to `Mombasa`, and `ksm` to `Kisumu`; other county labels are trimmed and title-cased.

## Additional Output Fields

- **`Order Date`**: Parsed as a datetime value.
- **`Order No`**: Stored as a nullable integer.
- **`Customer`**: Replaced with a pseudonymous label in the cleaned workbook.
- **`Return_Flag`**: Indicates `RETURN_REVIEW` for negative quantities and `NORMAL` otherwise.
- **`Line_Total_KES`**: Calculated as `Qty × Unit Price`; return values remain negative and reduce the net total.

## Dataset Summary

- **Raw rows loaded:** 185
- **Fully blank rows removed:** 5
- **Exact duplicate rows removed:** 6
- **Cleaned rows exported:** 174
- **Unique orders:** 174
- **Unique customers:** 29
- **Date range:** 1 August to 30 September 2026
- **Flagged returns:** 3 rows totaling `-KES 137,700`
- **Gross line total for normal rows:** KES 11,746,350
- **Net line total including returns:** KES 11,608,650

These are observed-period totals, not forecasts.

Customer aliases are assigned in alphabetical order from the original customer values and are consistent across the derived files. No reverse-lookup mapping is stored. The client-provided source workbook remains unchanged.

## Files

| File | Purpose |
| --- | --- |
| `otieno_orders_practice.xlsx` | Original input workbook; kept unchanged |
| `cleaning.py` | Script that audits, cleans, summarizes, and exports the order book |
| `otieno_orders_cleaned.xlsx` | Cleaned workbook output |
| `otieno_orders_cleaned_new.xlsx` | Fallback output name when the primary output workbook is locked |

The cleaned workbook contains the seven source fields plus `Return_Flag` and `Line_Total_KES`.

## Workflow

```text
otieno_orders_practice.xlsx
              |
              v
        Audit source data
              |
              v
 Remove blank rows and exact duplicates
              |
              v
 Standardize counties and numeric fields
              |
              v
 Preserve and flag returns; calculate line totals
              |
              v
      otieno_orders_cleaned.xlsx
```

## Client Confirmation Note

Hello Otieno,

Before I proceed with the analysis, please confirm these figures calculated from the August and September order book:

- **Total orders:** 174
- **Active customers:** 29
- **Net revenue after returns:** KES 11,608,650

If any figure differs from your records, please let me know which one so I can trace it before proceeding.

Rachami

## Data Quality Note

**Otieno Wholesale Supplies — August–September 2026**

- **Source and integrity:** `otieno_orders_practice.xlsx` (`Orders` worksheet). The source workbook is preserved unchanged; transformations are applied in the separate cleaning pipeline.
- **Record reconciliation:** 185 rows loaded; 5 fully blank rows and 6 exact duplicate rows removed, leaving 174 rows for analysis.
- **Standardization:** 17 distinct nonblank county spellings/abbreviations were standardized to 10 named counties; missing counties are labeled `Unknown`. The 57 text-formatted unit prices, such as `KES 1,850`, were converted to numeric values.
- **Retained exceptions:** Four orders with missing counties were retained as `Unknown`. Three negative-quantity return rows were retained and flagged `RETURN_REVIEW`; their combined line value is `-KES 137,700`. Client accounting treatment remains to be confirmed.
- **Headline figures:** The cleaned workbook reports 174 orders, 29 customers, and net line value of KES 11,608,650. These figures are presented for client confirmation; they are not yet client sign-off.
- **Scope and limitations:** The data covers 1 August to 30 September 2026 only. This two-month period is not sufficient to infer seasonal demand or multi-quarter trends.