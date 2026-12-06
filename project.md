# Customer Churn Risk Analysis

**Client:** Otieno Wholesale Supplies, Mombasa Road  
**Project fee:** KES 30,000  
**Timeline:** 5 days, with one agreed milestone each day

An analysis of the client's order history to identify customers who may stop buying and estimate the sales value associated with those customers. The attached workbook covers August and September 2026 only. Risk scores will be indicative because the observation period is short.

## Objectives

- Audit and clean the source workbook without changing the original.
- Agree how to interpret returns and the buying-cycle thresholds before calculating churn risk.
- Identify and rank customers by low, medium, or high risk.
- Estimate sales value at risk from net order value after returns.
- Deliver a concise report, presentation, interactive dashboard, and ranked customer workbook.

## Data Source

`otieno_orders_practice.xlsx` is the client-provided source workbook. It contains:

| Worksheet | Contents |
| --- | --- |
| `Orders` | Order book; title in row 1, column headers on row 3, with blank separator rows among the records |
| `Notes` | States that prices are per bag/bale and negative quantities represent goods returned |

The order dates span 1 August to 30 September 2026. Customer identity is based on the `Customer` field. The workbook has county and product information, but no branch, channel, customer phone, discount, reported-total, or order-status fields.

### Expected Fields

| Field | Description |
| --- | --- |
| `Order Date` | Order date |
| `Order No` | Order identifier; repeated identical order records appear in the sheet |
| `Customer` | Customer name used to group orders |
| `County` | Customer/order county; includes variants and blanks |
| `Product` | Product name |
| `Qty` | Quantity ordered; negative values denote goods returned according to the `Notes` sheet |
| `Unit Price` | Unit price; values may be numeric or formatted as KES text |

## Known Data Quality Issues

- Blank separator rows occur within the order table and must not be treated as orders.
- Some order records are repeated, including repeated order numbers with matching details; confirm exact duplicates before removing them.
- County values use inconsistent capitalization, spacing, and abbreviations, including `NAIROBI`/`Nairobi`, `nrb`, `MOMBASA`/`Mombasa`, `msa`, and `ksm`.
- Some county values are blank.
- Unit prices mix numeric values with text such as `KES 1,850`.
- Negative quantities are returns, not automatically invalid records. Their value should reduce net sales.
- Records are not always in date order.
- The workbook contains no order status, so completed-order filtering is not possible from this source alone.

## Analysis Method

### Cleaning and Validation

1. Keep the original workbook unchanged and work from a copy.
2. Audit the source rows and record each correction, duplicate decision, and exclusion with a reason.
3. Trim and standardize customer, county, and product labels while preserving the original values in the audit log.
4. Parse order dates and convert numeric or KES-formatted unit prices to numeric KES values.
5. Review repeated order numbers and remove only confirmed exact duplicate records.
6. Preserve negative quantities as returns; calculate line value as `Qty × Unit Price` and net sales as sales less returns.
7. Exclude invalid records only under agreed rules and retain an exclusion log alongside the cleaned data.

### Churn Definition and Risk Scoring

A customer is a candidate for churn risk if they purchased in August but had no purchase in September, or if their order frequency or net order value declined materially between the two months.

The inactivity window, comparison method, and risk-score thresholds are **pending client confirmation**. Once agreed, customers will be rated high, medium, or low risk. With only two months of data, these are screening indicators rather than statistically robust predictions or proof that a customer has churned.

### Revenue at Risk

For each at-risk customer, estimate monthly net order value from valid, cleaned orders. The workbook supports a two-month comparison only. Any 3-month or 12-month estimate would be an extrapolation from limited data and must be clearly labeled as illustrative, or omitted if the client prefers observed-period figures only.

There is no order-status field. Net order value is calculated from quantity and unit price, treating negative quantities as returns as specified in the workbook notes. Confirm whether this is an acceptable revenue proxy and whether any other adjustments are required.

## Cleaning and Analysis Decisions

| Issue | Proposed correction | Confirmation / note |
| --- | --- | --- |
| Blank rows | Ignore separator rows; report row counts before and after cleaning | Do not count as orders |
| Customer identity | Trim and standardize customer names | Confirm handling of any blank customer names |
| County labels | Normalize known case, whitespace, and abbreviations | Map `nrb`, `msa`, and `ksm` only after confirming intended counties |
| Repeated orders | Review repeated order numbers and exact row matches | Remove only confirmed duplicate entries |
| Unit price | Parse numeric and KES-text values as KES | Retain original values for traceability |
| Returns | Keep negative quantities and calculate negative line value | Workbook notes identify negative quantities as goods returned |
| Net order value | Sum `Qty × Unit Price`, including returns | No discounts or separate refund/status fields are provided |
| Churn window | Compare August with September as the initial approach | Confirm the appropriate wholesale buying cycle |
| Revenue horizons | Prioritize observed monthly values and two-month change | Longer projections are optional, illustrative extrapolations |

## Deliverables

| Deliverable | Description |
| --- | --- |
| 4-page PDF report | Findings, methodology, revenue impact, limitations, and recommendations |
| 5-slide deck | Presentation-ready summary for the client |
| Interactive dashboard | Explore risk by customer, county, and product |
| At-risk customer list (Excel) | Customers ranked by risk, with estimated sales value at stake |

## Milestones

| Day | Task | Success criteria |
| --- | --- | --- |
| Monday | Receive data and assess quality | Workbook structure, date coverage, data issues, and cleaning rules are documented |
| Tuesday | Clean data and analyze churn risk | Cleaned dataset and exclusion log are complete; churn definition is agreed and customer risk scores are calculated |
| Wednesday | Estimate revenue at risk and build dashboard | Revenue-at-risk estimates and ranked Excel list are ready; dashboard explores risk by customer, county, and product |
| Thursday | Write report and prepare deck | 4-page PDF report and 5-slide deck are drafted and reviewed |
| Friday | Deliver and present | Client receives all deliverables and can open the report, deck, dashboard, and Excel list |

## Open Questions and Caveats

- Confirm that `otieno_orders_practice.xlsx` is the correct source file and that the included counties are in scope for the Mombasa Road client.
- The workbook contains `County`, not `Branch`; confirm whether county is the intended geographic breakdown.
- Confirm the client's normal buying cycle and whether August-versus-September inactivity is appropriate.
- Confirm that negative quantity × unit price should be netted against sales as the revenue-at-risk basis.
- Confirm how blank county values should be displayed and whether they should be retained in customer totals.
- The workbook covers only two months. Customer risk ratings and any longer-term revenue estimates are indicative.
- Confirm whether repeated order-number rows are duplicate records or valid separate transactions.

## Data Handling

- Preserve the client-provided workbook unchanged.
- Keep the cleaned dataset and exclusion log separate from the source workbook.
- Do not interpret risk scores as certain churn predictions or extrapolated revenue as guaranteed future revenue.

## Project Workflow

```text
otieno_orders_practice.xlsx
                    |
                    v
          Audit + cleaning rules
                    |
                    v
 Cleaned orders + returns + exclusion log
                    |
                    v
 Confirm churn and revenue definitions
                    |
                    v
 Customer risk scores + sales value at risk
                    |
        +-----------+-----------+
        v           v           v
   PDF report   5-slide deck  Interactive dashboard
                    |
                    v
       Ranked at-risk customer Excel
```
