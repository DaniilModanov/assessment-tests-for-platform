# Task 2. QA strategy for a mobile trading app

Context: iOS and Android, first public release in two weeks, no tests, no QA documents, real money.

Related documents: [test plan](test-plan.md), [release readiness checklist](release-checklist.md), [risk matrix](risk-matrix.md).

My assumptions, which I would confirm on day one:

- the app talks to a backend that owns balances and orders, prices come over a streaming connection;
- there is a staging environment with fake funds, or one can be made in the first days;
- identity verification, payments and market data come from third parties;
- features can be switched off from the server. If not, this is my first request to the team.

## 1. Where I start

I do not start with writing test cases. In two weeks it is impossible to cover everything, so the first job is to learn what can hurt users most and whether we can stop it after release.

**Day 1: understand**

- Install the latest build on one iPhone and one Android phone and go the whole way as a customer: sign up, verify, deposit, buy, sell, withdraw. Write down everything that looks wrong or unclear.
- Talk to a developer, the product owner and support or compliance for 30 minutes each. I ask the same thing: which part of the app they trust least.
- Read the crash reports, the open bugs and the last month of merged changes. Areas that change often and have no tests go to the top of the list.

**Day 2: agree on the rules**

- Draw one page with the path of money: where the balance is stored, who changes it, what happens if a step fails halfway.
- Fill in the first risk matrix with the team, so that priorities are shared and not only mine.
- Agree on what blocks the release, who makes the final decision, and how we stop trading or roll back if something goes wrong.

**Day 3: make the work visible**

- A smoke checklist of 15 to 20 minutes that runs on every build.
- Bug severity rules. Anything that shows or moves a wrong amount is critical, no matter how rare it is.
- A build that anyone can install, with its version, environment and change list.

If on day three it is clear that money paths are unstable, I say so at once and offer options: a smaller first release, a limited group of users, or a later date. Bad news is cheap on day three and expensive on day thirteen.

## 2. How I approach testing

I go by risk, and I test each thing at the lowest level where it can be checked.

| Layer | What it proves | Share of effort in the first two weeks |
|---|---|---|
| Backend API | Balances, fees, rounding, order states, limits, repeated requests, access to other people's data | Largest. Fast, stable, closest to the money |
| Mobile UI, by hand | Real journeys, unclear texts, interruptions, device differences | Large. There is no time to automate everything |
| Mobile UI, automated | Smoke only: login, price list, place an order, see it in history | Small |
| Non-functional | Load on market open, battery, start time, security basics | Targeted checks |

**Money and orders**

- Total before = total after + fees. I check this after every scenario, through the API and not only on the screen.
- The same order sent twice creates one order. This includes a double tap, a retry after a timeout and a request repeated by the network library.
- Partial fill, cancel during a fill, rejection, market closed, price moved between the tap and the execution.
- Boundaries: minimum lot, whole balance, one unit more than the balance, 8 decimal places, very small prices.
- Rounding is the same in the app, in the API, in the statement and in the notification.

**Mobile conditions**

- Network lost at the moment of order submission. After reconnection the user must see the true state of the order.
- Call, lock screen, switch to another app, killed process, low battery mode, change from Wi-Fi to mobile data.
- Old price on the screen. If the stream stops, the app must say so and must not let the user trade on a stale price.
- Update from the previous build with a logged-in session. For the first release, reinstall and restore on a new device.
- Device set by our audience: the current and the oldest supported OS versions, one small screen, one cheap Android, one Samsung, one Pixel. Emulators for width, real devices for the money paths.

**Security basics.** I am not a replacement for a penetration test, but I check the obvious: tokens are in Keychain or Keystore, nothing secret in logs, certificate pinning works, sessions expire, user A cannot read the order of user B by changing an ID, screens with balances are hidden in the app switcher.

**Exploratory sessions.** 60 to 90 minutes with one goal, for example "lose money because of bad network". They find what checklists miss, and the notes become the first regression cases.

## 3. QA inside a sprint

| Stage | What I do | Result |
|---|---|---|
| Ticket creation | Read the ticket before planning. Ask about errors, limits, empty states, permissions, analytics, and how to switch the feature off | Acceptance criteria that can be checked. No criteria means the ticket is not ready |
| Refinement | Short talk of three: product, developer, QA. Agree which checks are unit, API and UI | List of checks in the ticket, estimate includes testing |
| Development | Prepare data and API tests from the contract while the code is being written. Ask for test IDs in the UI | Tests are ready when the build is |
| Pull request | Unit and API tests run automatically. I read the diff of risky changes to see what else is affected | Broken code does not reach the common branch |
| Feature testing | Test on a build from the branch or behind a flag: criteria first, then exploratory, both platforms | Bugs go back while the developer remembers the code |
| Done | Criteria pass, no open critical or high bugs, new regression cases added, automated where it pays off | "Done" means tested, not "sent to QA" |
| Regression | Smoke on every build, full API suite every night, UI suite and manual checklist on the release candidate | Go or no-go with facts |
| After release | Watch crash rate, failed orders and support tickets. Every escaped bug gets a test and a short review of why we missed it | The suite grows from real failures |

Two habits keep this working. Testing starts on the first day of the sprint, not on the last two. And the code is frozen before the release candidate: after the freeze only fixes for blockers go in, each with its own retest.

## 4. The ideal regression suite

It is small enough to be trusted and fast enough to be run.

| Level | Contents | When | Time budget |
|---|---|---|---|
| Smoke | Login, balance, live price, buy, sell, order in history, logout | Every build, both platforms | 10 minutes |
| API regression | Orders, balances, fees, limits, permissions, repeated requests, contracts of third parties | Every merge and every night | 15 minutes |
| UI regression | 25 to 40 key journeys, on a device farm | Every night and on the release candidate | 45 minutes in parallel |
| Manual | Biometrics, push, deep links, payments with real providers, accessibility, new devices | Release candidate | Half a day |

Principles:

- Every test creates its own user and data. Order of execution does not matter.
- Money rules are checked through the API. The UI tests check that the user sees the right thing.
- External services are stubbed in the regular runs. A separate small set talks to the real sandboxes and warns us about contract changes.
- An unstable test is taken out of the blocking set the same day, with an owner and a deadline. A suite that is often red for no reason is ignored, including the day it is right.
- Each test names the risk it covers. If nobody can name it, the test is deleted.
- The measure of quality is the number of escaped bugs and the time to a trusted answer, not the number of tests.

For the first release I would have the smoke set, API checks for orders and balances, and the manual checklist. The rest is built in the following two to three months.

## 5. What would keep me up at night

1. **Duplicate or lost orders.** A user taps Buy in a lift, sees an error and taps again. Now there are two positions, or the first one went through and the app says it failed. It is the most likely way to lose a customer's money without any crash.
2. **A wrong or stale number that looks right.** A crash is visible. A price that stopped two minutes ago is not. While doing Task 1 I saw this on the public site: when the price service fails, the page shows $0.00 for every coin instead of an error (defect D-1 in the [README](../README.md)). In an app with a Buy button this would be a release blocker.
3. **A bad release cannot be recalled.** Store review takes time, and people update when they want. The gradual rollout in both stores works for updates, not for the very first version. So a server switch for each risky feature, a minimum supported version and our own limit on the share of users must be ready and tested before the release, not after the first incident.
4. **One user sees or uses another user's account.** Fast development without tests is exactly how a missing ownership check appears.
5. **The first busy day.** Real load comes with market volatility: everybody opens the app at the same moment, prices change faster, support is overloaded. We will not see this in staging with five testers.
6. **Nobody notices.** Without alerts on failed orders and balance mismatches we would learn about a problem from social networks. I would rather release with fewer features than without monitoring.

What would let me sleep: daily automatic reconciliation of balances, a tested way to stop trading, a rollout that starts with 1% of users, and an agreed person who can press stop at any hour.
