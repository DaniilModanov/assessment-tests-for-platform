# Test plan: mobile trading app, first public release

| | |
|---|---|
| Product | Trading app for iOS and Android |
| Release | 1.0, two weeks from the start of testing |
| Prepared by | Daniil Modanov |
| Status | Draft. Items marked "to confirm" depend on the team |

## 1. Goal

Give the team a reliable answer to one question: is it safe to let real users trade with real money in this build.

## 2. Scope

| In scope | Out of scope for 1.0 |
|---|---|
| Registration, login, biometrics, session, recovery | Marketing site |
| Identity verification flow, including rejection and retry | Internal back office, apart from what is needed to check results |
| Balance, deposit, withdrawal | Doing the penetration test ourselves. An external specialist does it, we order it on day 1 and act on the findings |
| Price list, charts, asset page | Tablets and landscape mode, to confirm |
| Market and limit orders, cancellation, history | Languages other than English get a layout check only |
| Push notifications, deep links, forced update | |

## 3. Approach

| Type | Focus | Tool, to confirm |
|---|---|---|
| API | Orders, balances, fees, permissions, repeated requests | pytest with an HTTP client |
| UI automation | Smoke journeys on both platforms | Appium or Maestro |
| Manual and exploratory | Money journeys, interruptions, clarity of messages | Real devices, session notes |
| Performance | Price stream and order placement at 3 times the expected peak | k6 or Locust |
| Security basics | Storage, transport, sessions, access to other users' data | Proxy, OWASP MASVS as a checklist |
| Compatibility | Devices from section 5 | Real devices and a device farm |
| Accessibility | Text scaling, screen reader on the order screen, contrast of red and green | VoiceOver, TalkBack |

## 4. Priorities

| Priority | Area | Depth |
|---|---|---|
| P0 | Order placement, balance, withdrawal, login | API and UI, both platforms, all known failure modes |
| P1 | Identity verification, deposit, price freshness, history | Main paths and the key failures |
| P2 | Charts, notifications, settings, profile | Main path |
| P3 | Texts, animations, rare settings | As time allows |

## 5. Environments and devices

- Staging with fake funds and sandboxes of payment and verification providers. Production check with a team account and minimum amounts.
- iOS: the newest version and the oldest supported one, a large and a small screen.
- Android: the newest version and the oldest supported one, a Pixel, a Samsung and one phone with 4 GB of memory.
- Networks: Wi-Fi, LTE, 3G profile, 5% packet loss, airplane mode during a request.

## 6. Schedule

| Days | Work | Result |
|---|---|---|
| 1 to 3 | Product study, risk session, smoke checklist, access and devices. External security test ordered | Risk matrix, agreed release rules |
| 4 to 6 | API checks for orders and balances, first full manual pass | First quality report |
| 7 to 8 | Failure scenarios: network, repeated requests, interruptions. Load test | List of blockers |
| 9 | Code freeze, release candidate 1 | Build under change control |
| 10 | Regression on both platforms, security basics | Go or no-go data |
| 11 to 12 | The candidate goes to the team and the beta group for two days. Fixes and retest, findings of the external security test | Final candidate, share of sessions without a crash |
| 13 | Rehearsal of stop and rollback, store release preparation | Signed checklist |
| 14 | Release, access open to 1% of users through a server flag, monitoring | Decision on the next step |

## 7. Entry and exit criteria

Testing of a build starts when it installs, its version and change list are known, unit tests pass and the smoke checklist passes.

The release can go when:

- all P0 and P1 checks are executed, P0 passed without exceptions;
- there are no open critical or high bugs, medium ones are accepted in writing by the product owner;
- balances match to the last digit after the full regression;
- at least 99.5% of sessions in the beta have no crash;
- monitoring, the stop switch and the rollback were tried in practice.

## 8. Bug severity

| Severity | Meaning | Reaction |
|---|---|---|
| Critical | Wrong amount, lost or duplicate order, access to someone else's data, crash in a money journey | Work stops until fixed |
| High | Main function does not work, there is no workaround | Fixed before the release |
| Medium | Works with a workaround, or fails rarely outside the money journeys | Decision by the product owner |
| Low | Cosmetic | Backlog |

## 9. Main risks of the plan itself

| Risk | What I do |
|---|---|
| New features keep coming until the last day | Freeze on day 9, agreed on day 2 |
| Staging differs from production | List the differences early, plan a small check in production |
| One tester for two platforms | Order by risk, short daily help from developers, beta group |
| A blocker is found during the beta | A fix in a money journey means release candidate 2 and two new days of beta. The release date moves, the beta is not cut |
| The external security test is not finished in time | Order it on day 1, start with money and access to other users' data. What is left is accepted in writing or moves the release |
| Store review delays the release | Send the build early with a manual release date |

## 10. Reporting

Every day a short message: what was checked, new blockers, how the risk picture changed, what I need. Before the release: the completed [checklist](release-checklist.md) and a recommendation.
