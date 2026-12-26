# MultiBank QA challenge

UI, API and visual tests for the public MultiBank site [mb.io](https://mb.io/en), plus a QA strategy for a mobile trading app.

Python 3.12+, pytest, Playwright, Allure.

## Change of the target

The brief names `trade.multibank.io`. In a clean session it redirects to the login page, and the brief asks not to create accounts. As agreed by email, the tests run against the public site `mb.io`. Scenarios are mapped like this:

| Brief | Checked on mb.io |
|---|---|
| Top navigation | Header of every page |
| Spot trading section and pairs | "Spot market" on [/en/explore](https://mb.io/en/explore) |
| Categories of pairs | Hot, Gainers, Losers |
| Marketing banners | Three promo cards on Explore, between the title and the market table |
| About Us > Why MultiBank | "Why MultiBank Group?" on [/en/company](https://mb.io/en/company), menu item Company |
| App Store and Google Play links | One smart link `mbio.go.link`. It picks the store by device, so each platform is checked separately |

## Run

```bash
make test
```

The first call creates a virtual environment, installs dependencies and browsers, then runs all tests in Chromium. It needs only Python 3.12 or newer and `make`. No accounts or secrets are used.

| Command | What it does |
|---|---|
| `make test BROWSER=firefox` | All tests in another browser: `chromium`, `firefox`, `webkit` |
| `make cross-browser` | All tests in three browsers |
| `make smoke` | Five tests that show whether the site is usable, about 10 seconds |
| `make mocked` | Only tests with stubbed market data |
| `make report` | One HTML file from the last results, needs Node.js |
| `make lint` | ruff, strict mypy and project rules |

Without `make`:

```bash
pip install -r requirements.txt && playwright install && pytest
```

## Where to look

| Deliverable | File |
|---|---|
| Task 1, tests | [tests](tests) |
| Sample report with cross-browser runs | [reports/allure-report.html](reports/allure-report.html), download and open in a browser |
| Task 2, answers | [docs/qa-strategy.md](docs/qa-strategy.md) |
| Test plan | [docs/test-plan.md](docs/test-plan.md) |
| Release readiness checklist | [docs/release-checklist.md](docs/release-checklist.md) |
| Risk matrix | [docs/risk-matrix.md](docs/risk-matrix.md) |

## Results

Local run on macOS, 25 December 2026.

| Browser | Passed | Known defects | Failed |
|---|---|---|---|
| Chromium | 85 (67 UI and visual, 5 API, 13 framework) | 3 | 0 |
| Firefox | 67 | 3 | 0 |
| WebKit | 67 | 3 | 0 |

API and framework tests do not use a browser, so they run once, together with Chromium. Allure shows the known defects as skipped: 3 tests in 3 browsers, 9 in total.

### Defects found

Each one has a test that expects exactly this symptom, so the run stays green. Any other failure of the same test is reported as a failure. When a defect is fixed, the run turns red until the marker is removed.

| ID | Severity | Defect | Steps |
|---|---|---|---|
| D-1 | High | When the price service fails, every asset is shown at **$0.00** with a change of 0.00%, including BTC. The user sees a false price instead of an error. [Screenshot](docs/images/d1-zero-prices.png) | Block `**/marketdata/prices*` with status 500, open Explore |
| D-2 | Medium | Prices below one cent are rounded to $0.00. SHIB costs about $0.000003 and looks free | Open Explore, scroll the table to SHIB |
| D-3 | Low | The 404 page has no `<title>`, the browser tab shows a bare address | Open `/en/any-wrong-address` |

### Observations

These may be intended, so there are no failing tests for them.

- **O-1.** The price of MBG, the company's own token, was about 36 hours old in the API, while all other listed assets were updated within minutes. The page does not show that the price is old.
- **O-2.** The home page has no `<h1>`. This matters for search engines and screen readers.
- **O-3.** The App Store listing does not exist in the US and GB stores. The link from the site gives 404 there. This is probably a licensing decision, but the site does not explain it.
- **O-4.** After an error the table shows "Please try again" for about five seconds, then returns to the loading state and repeats this in a loop.
- **O-5.** Language and download icons in the header are `div` elements without an accessible name. A screen reader cannot announce them.
- **O-6.** Coin icons on the production site are loaded from `static.mb-dev.io`, which looks like a development domain.
- **O-7.** A change of 0.00% has the same green indicator as growth.

## Design

```
config/     settings, every value can be changed with an environment variable
core/       tools that know nothing about MultiBank: locators, waits, checks, links, screenshots
common/
  api/      client and data models of the public market services
  data/     expected menu, texts, viewports
  mocks/    stubs for market data: fixed prices, errors, silence, slow answers
  web/      pages and components: header, footer, spot table
tests/
  ui/       four scenarios of the brief
  api/      contract and consistency of market data
  visual/   screenshot comparison
  unit/     checks of the framework itself
```

**Pages act, tests assert.** A page object gives elements and actions. Expected values live in `common/data`, so a new menu item is one new line and no new code.

**Live and stubbed tests are separate.** Prices change every second. Live tests compare the table with the API answers received by the same page and never expect a fixed price. Exact formatting, failures and slow loading are checked with stubbed data, where the result is always the same.

**A failure test first proves that the failure happened.** An empty table right after opening means only "not loaded yet". The tests wait for the error message or for the failed response, and only then check the page.

**No fixed pauses.** Playwright assertions wait for a state. `scripts/check_tests.py` rejects `sleep` in tests.

**Third-party scripts are blocked.** Analytics, ads and chat are not under test. They slow the pages down, and test visits would spoil the company's statistics. `BLOCK_THIRD_PARTY=false` turns them on.

**An unavailable site is not a defect.** During development mb.io answered 502 once. Page opening retries gateway errors twice and then reports `SiteUnavailableError` instead of a misleading "element not found".

**Early clicks.** Buttons are visible before React attaches its handlers, and such a click is lost. `click_to_reveal` repeats the click only while the target is still hidden.

**Links closed by bot protection are reported, not hidden.** External sites may answer 403 to scripts. These links are listed in the report as not verified. For mb.io itself any status from 400 is a failure.

**Selectors.** The site has no test IDs. I use roles and names first, then stable attributes such as `data-slot` and cell IDs. Style classes are used in one place, for the direction of the price change: colour is the only sign of it in the page. In a real project I would ask developers for test IDs.

## Coverage

| Scenario | Tests |
|---|---|
| 1. Navigation and layout | Items and their order, destination of each item, new tab for $MBG, four desktop sizes, breakpoint 1024/1023, sticky header |
| 2. Trading | Section, order of pairs in three categories against the API, all fields of each pair, asset page, exact formatting, switching |
| 3. Content and links | Text, picture and position of banners, store redirect for iPhone and Android, both store listings, QR code, every block of Why MultiBank |
| 4. Negative cases, all four options | Invalid routes, broken links, mobile menu on three phones and no horizontal scroll, failed and slow data loading, recovery |
| Bonus | API contract, visual checks, parameterized data |

## Assumptions and limits

- English version only. The locale is a setting, but expected texts are English.
- The App Store listing is checked in the UAE store. Change it with `STORE_COUNTRY`.
- Price age is judged only for BTC and ETH, which trade all the time. For other assets it is attached to the report.
- Company figures are checked by format, for example "25+", because the numbers change.
- Visual baselines are made on macOS. On another system visual tests are skipped until `make baselines` is run there.
- WebKit is the engine of Safari, not Safari itself. Mobile layout is checked by window size, not on real phones.
- Workers are limited to three on purpose: this is somebody's production site.
