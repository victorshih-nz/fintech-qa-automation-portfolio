# Sample Defect Report (Standardised QA Template)

> This sample illustrates the structured defect reporting format used for developer handoff, severity/priority triage, and audit traceability.

---

### Defect ID: `BUG-DEMO-001`
- **Title:** `[Checkout][problem_user] Last Name field fails to retain user input, blocking checkout completion`
- **Severity:** High (S2 — Core checkout workflow blocked for affected user profile)
- **Priority:** High (P1 — Directly impacts conversion/revenue)
- **Status:** Open (Reproducible 100%)
- **Environment:** `https://www.saucedemo.com/` · Chromium (Playwright 1.50) · Windows 11
- **Related Requirement / Test Case:** `REQ-UI-05` / `TC-UI-06`

#### Preconditions
1. Navigate to `https://www.saucedemo.com/`.
2. Log in using test account `problem_user` / `secret_sauce`.
3. Add `"Sauce Labs Backpack"` to the cart and navigate to `/checkout-step-one.html`.

#### Steps to Reproduce
1. Enter `"Victor"` into the **First Name** field (`[data-test="firstName"]`).
2. Enter `"Shih"` into the **Last Name** field (`[data-test="lastName"]`).
3. Enter `"1051"` into the **Zip/Postal Code** field (`[data-test="postalCode"]`).
4. Click **Continue** (`[data-test="continue"]`).

#### Expected Result
- Each field retains its entered value (`First Name = "Victor"`, `Last Name = "Shih"`, `Postal Code = "1051"`).
- Clicking **Continue** advances the user to `/checkout-step-two.html` (Checkout Overview).

#### Actual Result
- Typing into the **Last Name** field overwrites the **First Name** field instead of populating **Last Name**, leaving **Last Name** empty.
- Clicking **Continue** fails with validation error: `Error: Last Name is required`.

#### Root-Cause Hypothesis & Developer Notes
- Event handler / state binding on the `lastName` input appears wired to the `firstName` state setter for the `problem_user` feature flag.
- **Suggested Regression Guard:** Add a unit/UI assertion verifying field isolation (`firstName.input_value()` remains unchanged after filling `lastName`).
