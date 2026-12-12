# JMeter — 3 load-test scenarios (STQA guideline #3)

Test plan file: **`OrangeHRM_LoadTest.jmx`** (open it in JMeter GUI to show in viva,
or run non-GUI below). Target: `opensource-demo.orangehrmlive.com` (HTTPS).

| Scenario | Thread Group | Users | Ramp-up | Loops | Sampler |
|---|---|---|---|---|---|
| **LT-01 Baseline** | TG1 | 10 | 5 s | 1 | `GET /web/index.php/auth/login` |
| **LT-02 Stress** | TG2 | 50 | 10 s | 3 (150 samples) | `GET /web/index.php/auth/login` |
| **LT-03 Dashboard load** | TG3 | 100 | 20 s | 2 (200 iterations) | `GET /web/index.php/dashboard/index` — without a session it redirects (302) to the login page, so each iteration is recorded as a redirect chain (302 + 200) |

Every sampler has a **Response Assertion: HTTP 200**, an
**Aggregate Report** listener, and a browser-like `User-Agent` header.

## Run (non-GUI, same command as Jenkins)

```bash
jmeter -n -t jmeter/OrangeHRM_LoadTest.jmx \
       -l reports/jmeter-results.jtl \
       -e -o reports/jmeter-dashboard
```

- `reports/jmeter-results.jtl` — raw results of every sample
- `reports/jmeter-dashboard/index.html` — HTML dashboard (response times, throughput, errors)

## Reading the results (viva points)

- **Samples** = requests sent · **Avg/Min/Max** = response time in ms
- **Error %** = failed samples ÷ total samples (goal: 0 % for LT-01/LT-02)
- **Throughput** = samples per second the server handled
- Compare LT-01 vs LT-02: as users increase, average response time increases —
  that is the expected load behaviour and is exactly what this plan demonstrates.

## Honest limitation

OrangeHRM login is a browser session flow (CSRF/session cookies), so this plan
measures server response under concurrent page load rather than 100 real
logged-in sessions. For an exam demo this is the standard, explainable approach;
the PDF report states this limitation explicitly.
