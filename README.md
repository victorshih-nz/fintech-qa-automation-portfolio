# FinTech & Web QA Automation Portfolio (Python + Playwright + pytest + CI/CD)

A production-style **Quality Engineering & Test Automation Portfolio** designed for New Zealand Banking, Investment, and FinTech environments. Built with **Python, Playwright (Page Object Model), pytest, JSON Schema validation, and GitHub Actions CI/CD**, backed by ISTQB-aligned QA governance artifacts.

**Author:** Victor Shih — Test Engineer & QA Analyst | Systems Analyst | ISO/IEC 27001:2022 Lead Auditor  
**Links:** [LinkedIn](https://www.linkedin.com/in/victor-shih-593984113/) · [Portfolio](https://victorshih-lab.trade/) · [GitHub](https://github.com/victorshih-nz)

---

## Architecture & Scope

| Layer | Target System Under Test (SUT) | Patterns & Assertions |
|---|---|---|
| **Web UI E2E (`tests/ui/`)** | [SauceDemo](https://www.saucedemo.com/) | Playwright, Page Object Model (`pages/`), authentication, sorting, cart state, **checkout tax & grand-total financial accuracy**, negative validation |
| **Portfolio Smoke (`tests/ui/`)** | [victorshih-lab.trade](https://victorshih-lab.trade/) | Live availability (HTTP 200), zero JS runtime/console errors, navigation link integrity |
| **FinTech FX API (`tests/api/`)** | [Frankfurter ECB FX API](https://api.frankfurter.dev/) | NZD base rates, strict JSON Schema validation, **multi-currency conversion linearity**, historical immutability, negative/boundary checks, SLA response time |
| **QA Governance (`docs/`)** | ISTQB / ISO 27001-informed docs | [Test Plan](docs/Test_Plan.md), [Test Cases](docs/Test_Cases.md), [Requirements Traceability Matrix](docs/Requirements_Traceability_Matrix.md), [Sample Defect Report](docs/Bug_Report_Sample.md) |
| **CI/CD (`.github/workflows/`)** | GitHub Actions | Automated headless Chromium + API execution on push/PR/schedule, self-contained HTML report artifact upload |

---

## Project Structure

```text
qa-automation-portfolio/
├── .github/workflows/qa-ci.yml         # CI/CD pipeline (pytest + Playwright + HTML report artifact)
├── docs/
│   ├── Test_Plan.md                    # Risk-based test strategy, scope, entry/exit criteria
│   ├── Test_Cases.md                   # Structured manual/automated test case specifications
│   ├── Requirements_Traceability_Matrix.md # 100% REQ -> TC -> pytest function mapping
│   └── Bug_Report_Sample.md            # Standardised defect report example
├── pages/                              # Playwright Page Object Model (POM)
│   ├── login_page.py
│   ├── inventory_page.py
│   ├── cart_page.py
│   └── checkout_page.py
├── tests/
│   ├── conftest.py                     # Shared fixtures & Playwright screenshot-on-failure hook
│   ├── ui/
│   │   ├── test_ecommerce_checkout.py  # TC-UI-01 .. TC-UI-07
│   │   └── test_portfolio_smoke.py     # TC-PORT-01 .. TC-PORT-02
│   └── api/
│       └── test_fx_rates_api.py        # TC-API-01 .. TC-API-07
├── pytest.ini
└── requirements.txt
```

---

## Quick Start (Local Execution)

```bash
# 1. Create and activate virtual environment
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate

# 2. Install dependencies & Chromium browser
pip install -r requirements.txt
playwright install chromium

# 3. Run the full suite (generates reports/test_report.html)
pytest

# Optional: Run by marker
pytest -m api
pytest -m ui
pytest -m negative
```

---

## Why This Approach Matters in the AI Era

As AI-assisted coding increases software output velocity, disciplined **specification-driven verification, traceability, and automated regression gates** are essential to prevent subtle defects—especially in financial calculations, access control, and external API contracts. Every test case in this repository traces directly to a documented requirement in [Requirements_Traceability_Matrix.md](docs/Requirements_Traceability_Matrix.md).
