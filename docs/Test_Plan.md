# Test Plan — FinTech FX API & Web E2E Quality Assurance Suite

**Document Version:** 1.0  
**Author:** Victor Shih  
**Date:** 10 December 2026  
**Standard Alignment:** ISTQB Foundation Level (CTFL) & Risk-Based Testing  

---

## 1. Objective
Establish a repeatable, automated, and traceable test baseline covering:
1. **Transactional Web UI E2E Flows** (authentication, catalog sorting, cart state, and checkout financial calculations).
2. **FinTech Foreign Exchange (FX) REST API Contracts** (schema compliance, NZD conversion accuracy, historical immutability, error handling, and response SLA).
3. **Production Portfolio Availability** (smoke check for `victorshih-lab.trade` verifying HTTP status, runtime console cleanliness, and link integrity).

---

## 2. Scope

### In Scope
- **Functional UI Testing:** Login (valid, locked-out, invalid), price sorting, cart add/remove, checkout validation, and subtotal/tax/total arithmetic verification.
- **API Contract & Data Integrity Testing:** HTTP status codes, JSON Schema validation, NZD currency pair accuracy, linear conversion scaling, historical date lookups, and negative input handling.
- **Non-Functional Smoke Checks:** API latency SLA (`< 3.0s`), zero uncaught browser page/console errors.
- **CI/CD Regression Gate:** Automated execution via GitHub Actions on every push, pull request, and weekly schedule.

### Out of Scope
- Load / stress / soak testing against third-party public endpoints (to respect public API fair-use limits).
- Penetration testing or vulnerability scanning against third-party domains.
- Cross-browser visual pixel-diffing (Week 1 baseline targets Chromium; Firefox/WebKit matrix is planned for Phase 2).

---

## 3. Risk-Based Test Strategy

| Risk Area | Impact | Likelihood | Mitigation / Test Coverage |
|---|---|---|---|
| **Financial Rounding / Tax Miscalculation** | High | Medium | Automated arithmetic assertions on checkout subtotal, 8% tax, and grand total (`TC-UI-06`) plus FX conversion linearity (`TC-API-03`). |
| **Access Control / Authentication Bypass** | High | Low | Explicit negative tests for locked-out accounts and invalid/empty credentials (`TC-UI-02`, `TC-UI-03`). |
| **API Schema Drift / Breaking Contract** | High | Medium | Strict `jsonschema` validation on live FX responses (`TC-API-01`). |
| **UI Selector Fragility / Flaky Tests** | Medium | High | Page Object Model (`pages/`) using resilient `data-test` / role locators and Playwright auto-waiting. |
| **External Endpoint Latency** | Medium | Medium | Explicit timeout and SLA assertion (`TC-API-07`) with clear failure diagnostics. |

---

## 4. Test Environment & Tooling
- **Language / Runner:** Python 3.12+, `pytest`
- **UI Automation:** `playwright` + `pytest-playwright` (headless Chromium)
- **API Automation:** `requests`, `jsonschema`
- **Reporting:** `pytest-html` (self-contained HTML report) + failure screenshots
- **CI/CD:** GitHub Actions (`ubuntu-latest`)

---

## 5. Entry & Exit Criteria
- **Entry Criteria:** Target endpoints reachable (`HTTP 200`), Python virtual environment and Chromium binaries installed, requirements baseline frozen.
- **Exit Criteria:**
  - 100% of planned test cases (`16/16`) implemented and mapped in the Requirements Traceability Matrix.
  - 100% pass rate on CI/local execution for all P0/P1 critical path tests.
  - Zero unresolved Severity 1 (Critical) or Severity 2 (High) defects in automation code.
  - Self-contained HTML test report generated and archived.
