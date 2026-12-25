# Requirements Traceability Matrix (RTM)

Maintains 100% bidirectional traceability between business/system requirements, documented test cases, and automated `pytest` functions.

| Req ID | Requirement Description | Risk Level | Test Case ID | Automated Test Function | Layer |
|---|---|---|---|---|---|
| **REQ-UI-01** | Authorised users must authenticate and access the product catalog. | High | `TC-UI-01` | `tests/ui/test_ecommerce_checkout.py::test_valid_standard_user_login` | UI E2E |
| **REQ-UI-02** | Locked-out, empty, and invalid credentials must be denied with clear feedback. | High | `TC-UI-02`, `TC-UI-03` | `test_locked_out_user_cannot_login`, `test_invalid_credentials_rejected` | UI E2E |
| **REQ-UI-03** | Users must be able to sort items accurately by price ascending. | Medium | `TC-UI-04` | `test_sort_products_price_low_to_high` | UI E2E |
| **REQ-UI-04** | Shopping cart badge and contents must stay synchronised during add/remove actions. | Medium | `TC-UI-05` | `test_add_and_remove_cart_items` | UI E2E |
| **REQ-UI-05** | Checkout overview must accurately compute subtotal, 8% tax, and grand total. | Critical | `TC-UI-06` | `test_e2e_checkout_financial_calculations` | UI E2E |
| **REQ-UI-06** | Checkout must prevent progression when mandatory fields (Postal Code) are omitted. | High | `TC-UI-07` | `test_checkout_missing_postal_code_validation` | UI E2E |
| **REQ-PORT-01** | Portfolio website must be available (HTTP 200) with zero uncaught JS page errors. | Medium | `TC-PORT-01` | `tests/ui/test_portfolio_smoke.py::test_portfolio_homepage_loads_cleanly` | UI Smoke |
| **REQ-PORT-02** | Visible navigation links on the portfolio must contain valid `href` targets. | Low | `TC-PORT-02` | `test_portfolio_links_integrity` | UI Smoke |
| **REQ-API-01** | Latest NZD FX rate API must conform strictly to the documented JSON Schema. | Critical | `TC-API-01` | `tests/api/test_fx_rates_api.py::test_latest_nzd_rates_schema` | API |
| **REQ-API-02** | Currencies endpoint must expose major NZ/global currencies (NZD, AUD, USD, EUR, GBP). | Medium | `TC-API-02` | `test_supported_currencies_include_major_pairs` | API |
| **REQ-API-03** | FX conversion endpoint must scale linearly with requested transaction amount. | Critical | `TC-API-03` | `test_nzd_conversion_amount_linearity` | API |
| **REQ-API-04** | Historical FX lookup must return immutable reference rates for the requested business date. | High | `TC-API-04` | `test_historical_fx_rate_lookup` | API |
| **REQ-API-05** | Invalid currency codes and malformed dates must return clean 4xx responses (no 5xx). | High | `TC-API-05`, `TC-API-06` | `test_invalid_base_currency_returns_404`, `test_malformed_date_returns_client_error` | API |
| **REQ-API-06** | Latest FX rate endpoint must respond within the 3.0-second SLA threshold. | Medium | `TC-API-07` | `test_fx_api_response_time_sla` | API |

**Coverage Summary:** `14/14` requirements mapped (`100%`) -> `16` automated test cases across UI E2E, Smoke, and FinTech API layers.
