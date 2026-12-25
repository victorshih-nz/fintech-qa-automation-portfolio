# Test Cases Specification

All test cases below are automated via `pytest` and mapped 1-to-1 in [Requirements_Traceability_Matrix.md](Requirements_Traceability_Matrix.md).

---

## Suite 1: Web UI E2E — E-Commerce & Checkout (`tests/ui/test_ecommerce_checkout.py`)

| Test ID | Title | Priority | Type | Preconditions | Steps | Expected Result |
|---|---|---|---|---|---|---|
| **TC-UI-01** | Valid standard user login | P0 | Positive / Smoke | On SauceDemo login page | Enter `standard_user` + `secret_sauce` and click Login | Redirected to `/inventory.html`; product list is visible |
| **TC-UI-02** | Locked-out user rejected | P0 | Negative / Security | On SauceDemo login page | Enter `locked_out_user` + `secret_sauce` and click Login | Login blocked; error banner contains `"Sorry, this user has been locked out."` |
| **TC-UI-03** | Invalid & empty credentials rejected | P1 | Negative | On SauceDemo login page | Submit (a) empty password and (b) wrong password | Login blocked with accurate validation message for each case |
| **TC-UI-04** | Sort inventory by Price (Low to High) | P1 | Functional | Logged in as `standard_user` | Select `lohi` in sort dropdown | Displayed prices are strictly sorted in ascending numeric order |
| **TC-UI-05** | Add and remove cart items updates badge | P1 | Functional | Logged in as `standard_user` | Add 2 items, verify badge=`2`; remove 1 item, verify badge=`1` | Cart badge count updates immediately and matches cart page items |
| **TC-UI-06** | End-to-End checkout financial calculation | P0 | E2E / Financial | Logged in as `standard_user` | Add 2 items -> Checkout -> Enter customer info -> Review Overview -> Finish | `Item total` equals sum of item prices; `Tax` equals `round(subtotal * 0.08, 2)`; `Total == subtotal + tax`; confirmation banner `"Thank you for your order!"` displayed |
| **TC-UI-07** | Checkout form blocks missing Postal Code | P1 | Negative / Validation | 1 item in cart, on Checkout Step One | Fill First Name & Last Name, leave Postal Code empty, click Continue | Submission blocked; error banner contains `"Error: Postal Code is required"` |

---

## Suite 2: Live Portfolio Smoke (`tests/ui/test_portfolio_smoke.py`)

| Test ID | Title | Priority | Type | Preconditions | Steps | Expected Result |
|---|---|---|---|---|---|---|
| **TC-PORT-01** | Portfolio homepage loads cleanly | P1 | Smoke | Internet connectivity | Navigate to `https://victorshih-lab.trade/` | HTTP 200, non-empty page `<title>`, visible body content, zero uncaught page errors |
| **TC-PORT-02** | Primary links have valid non-empty `href` | P2 | Smoke / Integrity | Loaded `victorshih-lab.trade` | Inspect all visible `<a>` elements | At least 1 link present; no broken empty (`""`) or `javascript:void(0)` hrefs |

---

## Suite 3: FinTech FX Rate API (`tests/api/test_fx_rates_api.py`)

| Test ID | Title | Priority | Type | Preconditions | Steps | Expected Result |
|---|---|---|---|---|---|---|
| **TC-API-01** | Latest NZD rates schema & contract | P0 | Contract / Smoke | Frankfurter API reachable | `GET /v1/latest?base=NZD&symbols=AUD,USD,EUR,GBP` | HTTP 200; JSON strictly matches schema (`amount`, `base=="NZD"`, ISO date, positive numeric rates for all 4 currencies) |
| **TC-API-02** | Supported currencies catalogue | P1 | Functional | Frankfurter API reachable | `GET /v1/currencies` | HTTP 200; dictionary includes `NZD`, `AUD`, `USD`, `EUR`, `GBP` with non-empty names |
| **TC-API-03** | Currency conversion linearity (`amount=100`) | P0 | Financial Accuracy | Frankfurter API reachable | Call latest NZD->USD with `amount=1` and `amount=100` | `rate(100)` equals `rate(1) * 100` within ECB rounding tolerance (`±0.05`) |
| **TC-API-04** | Historical FX rate immutability | P1 | Data Integrity | Frankfurter API reachable | `GET /v1/2025-01-15?base=NZD&symbols=USD,AUD` | HTTP 200; returned `date` is `2025-01-15`; positive numeric rates for USD and AUD |
| **TC-API-05** | Invalid base currency returns 404 | P1 | Negative | Frankfurter API reachable | `GET /v1/latest?base=XYZ` | HTTP 404; JSON error body returned without 5xx server crash |
| **TC-API-06** | Malformed date returns client error | P1 | Negative | Frankfurter API reachable | `GET /v1/2025-99-99?base=NZD` | HTTP 4xx (`404` or `422`), never 200 or 5xx |
| **TC-API-07** | FX API response time SLA | P2 | Performance | Frankfurter API reachable | Measure elapsed time of `GET /v1/latest?base=NZD&symbols=USD` | HTTP 200 and response latency `< 3.0 seconds` |
