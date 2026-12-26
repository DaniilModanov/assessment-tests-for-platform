# Release readiness checklist

One "no" in the blocking part means no release. Exceptions are possible only in the second part, with a name and a date.

Release: ____  Build iOS: ____  Build Android: ____  Date: ____

## Blocking

### Money and orders

- [ ] Balance before = balance after + fees in every order scenario, checked through the API
- [ ] A repeated request, a double tap and a retry after a timeout create one order
- [ ] After a lost connection the app shows the true order state
- [ ] Amounts and rounding match in the app, the API, the history and the statement
- [ ] Trading is disabled and the user is warned when the price is out of date
- [ ] Withdrawal requires the second confirmation and respects limits
- [ ] No open critical or high bugs

### Security and access

- [ ] A user cannot read or change data of another user
- [ ] Tokens are in Keychain or Keystore, logs and analytics contain no personal or payment data
- [ ] Session expires, logout works on the server side, a lost device can be disconnected
- [ ] Findings of the external security test are closed or accepted in writing

### Ability to stop and recover

- [ ] Trading and each risky feature can be switched off from the server, tried on staging
- [ ] Minimum supported version forces an update, tried on both platforms
- [ ] Backend rollback was rehearsed, the time is known: ____ minutes
- [ ] On-call people for the first 72 hours are named, with contacts

### Monitoring

- [ ] Alerts: failed orders, balance mismatch, price delay, login errors, crash rate
- [ ] A test alert reached the person on call
- [ ] Automatic balance reconciliation runs every day

### Regression

- [ ] Smoke and full regression passed on the exact builds that go to the stores
- [ ] Oldest and newest supported OS versions are covered on real devices
- [ ] Load test passed at 3 times the expected peak

## Can be accepted with an owner and a date

| Item | Yes or no | Owner | Due date |
|---|---|---|---|
| Medium bugs reviewed by the product owner | | | |
| Release notes and known issues are ready | | | |
| Support team has answers for typical questions | | | |
| Accessibility: text scaling and screen reader on the order screen | | | |
| Start time under 3 seconds on the slowest supported phone | | | |

## Compliance and stores

- [ ] Risk warning, terms and privacy policy are approved by the legal team
- [ ] Restricted countries are blocked by the backend, not only by the store settings
- [ ] Store pages, screenshots, age rating and data collection forms match the app
- [ ] Test account for the store reviewers works

## Rollout

| Step | Share of users | Minimum time | Move on if |
|---|---|---|---|
| 1 | Team and beta | 2 days | No critical bugs |
| 2 | 1% | 24 hours | Crash-free sessions at least 99.5%, no balance mismatches |
| 3 | 10% | 24 hours | Failed orders within the normal level, support load is normal |
| 4 | 50% | 48 hours | The same |
| 5 | 100% | | |

Note: phased release in App Store and staged rollout in Google Play work for updates only. For version 1.0 the shares above are controlled by our own server flag, and the list of countries can be limited in the stores.

**Decision:** go / no-go  **Name:** ____  **Date:** ____
