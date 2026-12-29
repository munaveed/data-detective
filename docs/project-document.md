# AI Data Detective: project document

Dec 28, 2026 · Ibrahim Naveed

*This is the plan. The [README](../README.md) says what works so far.*

## Problem statement

Business data often goes wrong without anything crashing, so dashboards show wrong numbers and people act on them. A payments file loads twice, half a file goes missing, or a status changes from `delivered` to `DELIVERED`. Someone then has to search the tables by hand to find out why.

- **It is common.** 51% of data leaders in a 2026 survey named data quality their top data integrity priority ([Precisely](https://www.precisely.com/resource-center/infographics/state-of-data-integrity-and-ai-readiness-2026/)).
- **It is found late.** In a 2023 survey of 200 data professionals, 74% said business staff find problems first all or most of the time ([TDWI](https://tdwi.org/Articles/2023/05/04/Data-Downtime-Nearly-Doubled-Survey.aspx)).
- **It is slow to fix.** The same survey reported about 15 hours per incident. Monte Carlo, which sells a tool in this area, paid for it.

**Proposed solution:** AI Data Detective watches an online store’s tables and flags unusual numbers. An AI agent then investigates with read-only SQL, explains the likely cause with evidence and suggests a fix. A person approves the fix before anything changes.

**Users:** data analysts and data engineers who need to know why a dashboard number looks wrong.

## Existing work

This is not a new idea. The project aims to stand out through a public demo, published results and support for plain SQL tables without dbt.

| Existing work | What it is | How this project differs |
| --- | --- | --- |
| Monte Carlo | Paid enterprise monitoring with AI agents | Small, free to try, open code |
| Elementary | Open-source data monitoring for dbt | Works without dbt |
| [Agentic workflows portfolio](https://sarathadmail.github.io/agentic_workflows) | An agent that investigates failed dbt tests | Live demo and measured accuracy |
| [DataTrace](https://arxiv.org/pdf/2611.18926) | A research benchmark; seven models averaged about 48% root-cause accuracy | A working tool with a small test set of its own |

## Scope

Version 1 is one store dataset, five error types and one public demo, built in about two weeks.

- **Version 1:** daily sales chart, alerts, AI investigation, approved fixes, reset, live website
- **Version 2:** 50 test cases, a comparison experiment and a public results page
- **Out of scope:** user accounts, connecting other companies’ databases, real-time data, Slack or email alerts

## Requirements

The system must do these ten things in version 1.

| ID | Functional requirement |
| --- | --- |
| FR1 | Load the Olist CSV files into PostgreSQL |
| FR2 | Calculate sales, orders and payments for each day |
| FR3 | Raise an alert when a daily number is far from normal |
| FR4 | Add one of five known errors to the demo copy |
| FR5 | Let the AI investigate an alert using read-only SQL |
| FR6 | Show every query the AI ran and what it returned |
| FR7 | State the likely cause with evidence, or say “cause not found” |
| FR8 | Suggest a fix and run it only after a person approves |
| FR9 | Reset the demo to clean data |
| FR10 | Save every investigation so it can be reviewed and scored |

It must also meet these quality targets. The numbers are starting values to adjust after testing.

| ID | Quality | Target |
| --- | --- | --- |
| NFR1 | Safety | AI-written SQL can never change data |
| NFR2 | Cost | No AI call unless there is an alert, with a daily cap on live runs |
| NFR3 | Speed | Each query stops after 5 seconds |
| NFR4 | Security | API keys stay on the server and out of GitHub |
| NFR5 | Testing | All tests run automatically on every push |
| NFR6 | Honesty | Only measured results are published |

## Proposed architecture

The AI is called only after a check finds something unusual, and it reaches the database only through the safe query runner.

![Architecture: code does the fixed work; the AI only investigates](architecture.png)

### How one investigation runs

1. A check finds that a day’s sales are far from normal and saves an alert.
2. The user clicks Investigate.
3. The AI gets the alert and the table and column names, then asks for one query.
4. The query runner checks that the SQL is read-only, runs it and returns a small result.
5. The AI asks for another query or gives its answer, up to the query limit.
6. The website shows the cause, the evidence and a suggested fix.
7. The user clicks Approve, and the backend runs the matching fix that we wrote.

### Who does what

Anything with one fixed answer is done by code, because code is free and gives the same answer every time.

| Task | Done by |
| --- | --- |
| Load data, calculate daily numbers, raise alerts | Code |
| Choose what to check next and write the query | AI |
| Check that the query is safe and run it | Code |
| Explain the cause and choose a fix from our list | AI |
| Approve the fix | Person |
| Run the fix, score the test cases | Code |

## Data

The project uses the [Olist Brazilian e-commerce dataset](https://www.kaggle.com/olistbr/brazilian-ecommerce): about 100,000 real, anonymized orders from 2016 to 2018. Five of its files are needed, plus three tables of our own.

| Table | Source | Holds |
| --- | --- | --- |
| customers | olist\_customers\_dataset.csv | Customer and location |
| orders | olist\_orders\_dataset.csv | Order status and dates |
| order\_items | olist\_order\_items\_dataset.csv | Products in each order |
| payments | olist\_order\_payments\_dataset.csv | Payment type and value |
| products | olist\_products\_dataset.csv | Product category |
| load\_log | Ours | Each file load: name, time, row count |
| alerts | Ours | What looked wrong and when |
| investigations | Ours | Queries, answer, evidence, approval |

**Daily sales** means the total payment value of delivered orders, grouped by purchase date.

**Design choice:** the payments table has no rule blocking repeated rows. A strict rule would stop the “loaded twice” error before the tool could detect it.

### Error types in version 1

Several errors share a symptom on purpose, so the AI has to investigate instead of guessing.

| # | Error we add | What the dashboard shows |
| --- | --- | --- |
| 1 | A payments file is loaded twice | Sales too high |
| 2 | Half of a payments file is missing | Sales too low |
| 3 | Amounts are loaded in cents (25.00 becomes 2500) | Sales far too high |
| 4 | Status changes from `delivered` to `DELIVERED` | Sales too low |
| 5 | New customers have a blank state | Sales by state do not add up |

## Tech stack

| Part | Tool | Why |
| --- | --- | --- |
| Database | PostgreSQL on [Neon](https://neon.com/faqs/managed-postgres-databases-free-tier) | Real database; free plan has no time limit |
| Language | Python and SQL | Core skills for data roles |
| Backend | FastAPI | Simple way to build an API in Python |
| Website | HTML, CSS, JavaScript, Chart.js | No framework to learn |
| AI | DeepSeek API | Supports tool calls; tokens already available |
| Testing | pytest | Standard Python testing tool |
| Automation | GitHub Actions | Runs tests on every push |
| Packaging | Docker | Same setup on every machine |
| Hosting | [Render](https://render.com/docs/free) | Free; sleeps after 15 idle minutes and takes about a minute to wake |

## APIs

The project uses one outside API and exposes nine endpoints of its own.

### DeepSeek API

- **Model:** `deepseek-flash`, the cheaper of the two listed models
- **Base URL:** `https://api.deepseek.com`, in the OpenAI format
- **Feature used:** tool calls, with one tool named `run_query`
- **Price per 1M tokens, off-peak:** $0.15 input (not cached) and $0.60 output; peak prices are double ([DeepSeek pricing](https://api-docs.deepseek.com/quick_start/pricing.md))
- **Peak hours in Toronto (winter time):** 8–11 pm Sunday to Thursday and 1–5 am Monday to Friday, so the big test runs should avoid them

### Our endpoints

| Method | Path | What it does |
| --- | --- | --- |
| GET | `/api/sales/daily` | Daily numbers for the chart |
| GET | `/api/alerts` | Current alerts |
| POST | `/api/alerts/{id}/investigate` | Starts an investigation |
| GET | `/api/investigations/{id}` | Queries, cause, evidence and suggested fix |
| POST | `/api/investigations/{id}/approve` | Runs the approved fix |
| POST | `/api/demo/simulate` | Adds one known error to the demo copy |
| POST | `/api/demo/reset` | Restores clean data |
| GET | `/api/results` | Scores from the 50 test cases (version 2) |
| GET | `/health` | Shows that the app is running |

## Safety and token limits

The AI connects as a database user that can only read, so even a bad query cannot change data. The other limits are starting values.

| Limit | Starting value | Protects against |
| --- | --- | --- |
| Database user for the AI | SELECT only, store tables and load\_log only | Changed data, leaked answers |
| Statements per query | 1 | Hidden second commands |
| Rows returned to the AI | 20 | Wasted tokens |
| Time per query | 5 seconds | Slow or stuck queries |
| Queries per investigation | 6 | Endless loops |
| Live AI runs per day | 20 for the whole site | Unexpected cost |

- **Saved runs:** the demo can replay a real past investigation, clearly labelled “saved run”, when the daily limit is reached.
- **Keys:** stored as server environment variables, with `.env` listed in `.gitignore` before the first commit.
- **No hints:** the AI is never told which error was added, and no table or column name gives it away.

## Test plan

Automated tests prove that the code works; the 50 test cases measure how often the whole system is right.

### Automated tests (pytest)

- Each of the five errors changes the data as expected, and reset restores it
- Each check raises an alert on bad data and stays quiet on a normal day
- The query runner blocks INSERT, UPDATE, DELETE, DROP and multiple statements
- A fix does not run without approval
- AI replies are faked, so tests use no tokens

### Evaluation (version 2)

The planned split is 40 cases with one error and 10 with clean data. Only the scoring code knows the true cause.

| Measure | How it is calculated |
| --- | --- |
| Problems caught | Error cases with an alert ÷ all error cases |
| Correct causes | Error cases with the right cause ÷ all error cases |
| False alarms | Clean cases with an alert ÷ all clean cases |

**Research question:** does letting the AI run queries help it find the right cause? The same cases go to the AI twice: once with only the alert and table names, and once with the query tool.

No results exist yet. Scores are added here only after they are measured.

## Build plan

Version 1 takes 14 working days at 2–3 hours a day.

- [ ] Day 1: explore the Olist files and create the tables
- [ ] Day 2: GitHub repo, Python setup, database connection
- [ ] Day 3: load the CSV files
- [ ] Day 4: SQL for daily sales, orders and payments
- [ ] Day 5: checks that flag unusual days
- [ ] Day 6: errors 1–3 and reset
- [ ] Day 7: errors 4–5 and tests for all five
- [ ] Day 8: GitHub Actions and catch-up
- [ ] Day 9: safe query runner
- [ ] Day 10: AI investigates one error
- [ ] Day 11: run all five errors plus clean data and record what happens
- [ ] Day 12: website
- [ ] Day 13: Docker, deployment and daily cap
- [ ] Day 14: README, demo video and bug fixes

## Risks

| Risk | Plan |
| --- | --- |
| Real sales jump on days like Black Friday and cause false alarms | Compare with recent same weekdays; test on known busy days |
| The AI gives a confident wrong cause | Require evidence from a query; allow “cause not found” |
| Two visitors use the demo at once and mix their data | Allow one active demo at a time in version 1 |
| The free website is slow to wake | Put a short demo video in the README |
| The project runs late | Cut errors 4 and 5 before cutting tests |

## Open questions

- [ ] Which column links orders to payments, and which columns hold the amount and purchase date?
- [ ] Does the dataset licence on Kaggle allow this use? It is reported as [CC BY-NC-SA 4.0](https://scripts-and-tables.github.io/daa/data/): credit required, non-commercial, share-alike.
- [ ] How many hours a day are available for the build?
- [ ] Does the development PC have enough memory for Docker?
