# Risk matrix

Probability and impact are rated from 1 to 5. Score = probability x impact. The ratings are my starting point for the discussion with the team: they are made without knowledge of the code.

| Score | Level | Meaning |
|---|---|---|
| 15 to 25 | High | Blocks the release until the risk is reduced |
| 8 to 14 | Medium | Needs a plan and an owner |
| 1 to 7 | Low | Watch |

| ID | Risk | P | I | Score | How we reduce it | How we notice it |
|---|---|---|---|---|---|---|
| R1 | An order is duplicated or lost after a timeout, retry or double tap | 4 | 5 | **20** | Unique request key on the server, tests with broken network at each step | Alert on identical orders within seconds |
| R2 | User trades on a stale or false price | 4 | 5 | **20** | Time limit for the price age, trading disabled without a fresh price, price check on the server | Price delay monitor, comparison with a second source |
| R3 | Balance is wrong because of rounding, fees or a partial failure | 3 | 5 | **15** | Decimal types only, API tests of totals, one source of truth on the server | Daily reconciliation |
| R4 | User gets access to someone else's data or funds | 3 | 5 | **15** | Ownership tests for every endpoint with an ID, external security test | Alert on access errors, audit log |
| R5 | A bad version is in the stores and cannot be recalled | 3 | 5 | **15** | Server switches, forced update, staged rollout | Crash rate and failed orders by version |
| R6 | Backend does not hold the load during market volatility | 3 | 4 | 12 | Load test at 3 times the peak, limits, clear behaviour under overload | Latency and queue alerts |
| R7 | New features arrive until the last day and break tested parts | 4 | 3 | 12 | Code freeze, smoke on every build, flags | Failed smoke run |
| R8 | Identity verification or payment provider is down | 3 | 4 | 12 | Clear message, saved progress, retry | Provider status, share of failed attempts |
| R9 | App crashes on popular devices we did not test | 3 | 3 | 9 | Device set based on audience, beta group | Crash reports by model |
| R10 | Users from restricted countries can trade | 2 | 5 | 10 | Check on the server at registration and at order time | Report by country |
| R11 | Personal data leaks through logs or analytics | 2 | 5 | 10 | Review of logs and events, masks | Automatic search in logs |
| R12 | Store rejects the build or delays the review | 3 | 2 | 6 | Early submission, reviewer account, legal texts ready | Store status |
| R13 | Users do not understand an order or a fee and complain | 3 | 2 | 6 | Confirmation screen with the full cost, exploratory sessions | Support topics |

## Heat map

| Probability \ Impact | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| **5** | | | | | |
| **4** | | | R7 | | **R1, R2** |
| **3** | | R12, R13 | R9 | R6, R8 | **R3, R4, R5** |
| **2** | | | | | R10, R11 |
| **1** | | | | | |

The order of testing follows the score: R1 to R5 first and as deep as time allows. R2 is not theoretical. A similar failure is reproduced on the public site in Task 1, see D-1 in the [README](../README.md).
