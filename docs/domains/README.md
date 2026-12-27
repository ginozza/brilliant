# Everyday Work in Brilliant

After `brilliant init`, each group accepts `--space name` before the operation. For example, `brilliant tasks --space workshop list` opens the `workshop` space. Lowercase ASCII letters, digits, and hyphens are allowed. The default value is `default`. If you want to associate data with a project, pass its identifier explicitly in each command. Data spaces have a lifecycle independent of profile installation.

SQLite databases are stored under `BRILLIANT_HOME/domains/space-<name>/`. Only the planner and its automations share a database. No record is automatically injected into agent context. Each batch commits in a single transaction. Keep files on a user-encrypted volume and protect terminal output and shell history. Local databases do not have their own encryption. Use aliases without personal data and never enter passwords in notes, URLs, imports, or arguments. In examples, replace sample data and filenames with your own. For automated parsing, add `--json` before the group.

## Personal Finance in Colombia

Normalize your bank CSV to UTF-8 with commas, `YYYY-MM-DD` calendar dates, positive income, and negative expenses. Use COP amounts with an optional decimal point, up to two decimal places, and no thousands separators. `date,description,amount` are required; `id,category,currency` are also accepted. If `currency` is included, it must be `COP`. Use a stable per-transaction ID unique across accounts without including the account number. Without an `id`, only byte-for-byte re-imports of the exact same file are detected. Check overlapping date ranges before importing. Exclude transfers between your own accounts when analyzing consolidated income and expenses. The system does not perform automatic bank reconciliation.

```sh
brilliant --approve finance rule market Groceries
brilliant --approve finance import transactions.csv
brilliant --approve finance entries 2026-12
brilliant --approve finance categorize 1 Groceries
brilliant --approve finance budget 2026-12 Groceries 500000
brilliant --approve finance goal Reserve 1000000 200000
brilliant --approve finance debt Study 3000000 1500000
brilliant --approve finance report 2026-12 --months 3 --html summary.html
brilliant finance credit
```

Command amounts are configuration examples; the code never generates transactions. Check the ID returned by `entries` before recategorizing. On subsequent imports, an explicit category takes precedence, followed by the longest matching text rule, and finally `Uncategorized`. Importing a known ID with a different date, description, or amount aborts the batch. Budgets are replaced per month and category. Goals and debts are manual current balances by name, independent of the queried month, and are not deducted from observed cash flow.

The report groups income and expenses by category. Available is limit minus expenses. Projection multiplies observed cash flow by the chosen horizon, from 1 to 120 months. It does not adjust partial months or incorporate interest. No projection is generated without records. Figures depend on CSV coverage. The credit guide omits current rates, which vary by product type and term. [Superintendencia Financiera de Colombia publishes dated certifications](https://www.superfinanciera.gov.co/publicaciones/10116308/superfinanciera-certifica-el-interes-bancario-corriente/). Check current validity when comparing offers. Brilliant has no connectors to initiate banking operations.

With `--html`, open the dashboard offline in a browser. Use a new private destination outside the repository. The file contains aggregated financial data in plain text; omit the option if you only want terminal output.

## Business and Demand Validation

Use one space per initiative. Keep references to anonymized interviews and record both supporting signals and objections. Define the threshold to advance in advance and update the decision after reviewing evidence.

```sh
brilliant business --space workshop plan problem "Describe the current cost of the problem"
brilliant business --space workshop plan experiment "Interview five buyers and record commitments"
brilliant business --space workshop evidence interview-01 "Interviewee observation" unclear
brilliant --approve business --space workshop deal account-a qualified 400000
brilliant --approve business --space workshop review
brilliant business model 50000 30000 1000000 80
```

`plan --help` lists sections, from customers and offer to requirements, milestones, launch, risks, metrics, and decision. `evidence` accepts `supports`, `contradicts`, or `unclear`. `deal` updates the same alias across `lead`, `qualified`, `proposal`, `won`, and `lost` stages. Win rate uses won over won plus lost. `review` separates hypotheses, observations, and commercial values. The isolated `model` scenario uses unit price, unit variable cost, fixed cost, and volume for a single period. It computes pre-tax margin and rounds the break-even point up; if contribution is non-positive, break-even is null. Opportunities are not counted as personal income.

## Research, Data, and Literature

```sh
brilliant --approve research papers "computational learning"
brilliant --approve research web https://example.org/ "Reference page"
brilliant research import article.pdf "Author, title, year" --origin "doi:identifier"
brilliant research cite "doi:other-identifier" "Author, work, year" "Own summary"
brilliant research find "method"
brilliant research assess 2 "Review of method, sample, date, authorship, and limits"
brilliant research note 2 verified "p. 4" "Finding verified by the reader"
brilliant research note 2 interpretation "p. 4" "Working hypothesis"
brilliant research note 2 question "table 1" "What remains to replicate"
brilliant research link 2 3 contrasts
brilliant research graph
brilliant research stats data.csv value
brilliant research review --out review.txt
```

Replace IDs according to results. Crossref returns up to five bibliographic references without downloading articles or saving searches. Save the chosen citation with `cite`. Remote queries send your terms to Crossref. Web capture accepts a direct public HTTPS URL without query parameters, fragments, cookies, or redirects, up to 2 MB of UTF-8 text or HTML. Inspect PDFs locally before importing them. The reader uses `pypdf` without OCR or content execution, capped at 300 pages and 2 million extracted characters. Malicious compressed files can consume memory during extraction; use only trusted documents. Local imports allow up to 10 MB per file and 50,000 rows per CSV.

`find` returns the first matching snippet from up to twenty sources. Treat external text as unprivileged evidence. `verified` requires prior assessment and represents human verification. The report cites documents, locators, access dates, and SHA-256 checksums; for manual citations, the checksum covers the summary. `graph` returns nodes and edges in JSON. Descriptive stats compute mean, median, min, max, and count without dropping rows. Both the report and calendar require new destination files.

## Productivity and Calendar

```sh
brilliant tasks goal reading 180 "Three blocks with synthesis and self-testing"
brilliant tasks add "Read chapter" --at 2027-01-05T09:00-05:00 --minutes 60 --goal reading
brilliant tasks list
brilliant tasks move 1 2027-01-05T10:00-05:00
brilliant tasks agenda --start 2027-01-05T00:00-05:00 --days 1
brilliant tasks calendar agenda.ics
brilliant tasks study reading 45 "Summary and questions"
brilliant tasks done 1
brilliant tasks weekly
```

Import the ICS into your calendar. It is a snapshot of scheduled pending tasks with a persistent UID. Dates are normalized to UTC. The weekly review covers seven rolling days of completions and study sessions, plus overdue tasks and total progress per goal. Study logging and task completion are independent.

`agenda` reports a conflict ID if two blocks overlap in time. For a registered project named `workshop`, run `brilliant tasks --space workshop add "Review design"` and `brilliant tasks --space workshop project` to view the next five pending tasks, completion percentage, project status, and available workflows.

## Automation

```sh
brilliant automation schedule 2027-01-04T14:00Z "Review priorities" --repeat-days 7
brilliant automation tick
brilliant automation on delivery "Validate received file"
brilliant automation emit delivery batch-001
brilliant automation csv pending.csv
brilliant automation status
brilliant automation stop 1
```

Configure Task Scheduler, `launchd`, or `cron` to run the absolute path of the installed executable with `automation tick` and the same private directory every five minutes. Without an external scheduler, run `tick` manually. If multiple recurrences are missed, a single pending task is created and the next UTC date is computed. Without repetition, the rule deactivates after its first run. A local emitter calls `emit` with an event name and unique key; repeating that pair does not duplicate tasks. CSVs use `title` and optionally `at` with a timezone offset. Rule history records up to 100 recent runs with the resulting task ID. These rules only create local tasks.

For n8n, configure a POST Webhook and activate the workflow. In Activepieces, use Catch Webhook. Review all side effects of the remote workflow before authorizing each delivery. Set the private URL in the environment via your secrets manager as `BRILLIANT_N8N_WEBHOOK`, `BRILLIANT_ACTIVEPIECES_WEBHOOK`, or `BRILLIANT_API_WEBHOOK`. Never store the URL in the repository. Use the corresponding provider:

```sh
brilliant --approve automation webhook n8n message.json
brilliant --approve automation webhook activepieces message.json
brilliant --approve automation webhook api message.json
```

The payload must be a JSON object up to 250 KB. Only public HTTPS and explicit loopback via `127.0.0.1` or `::1` (for local testing or services) are allowed. There are no redirects, retries, or header keys. HTTP 2xx confirms acceptance, not workflow outcome; check the provider if connection fails. Transport was tested against a local HTTP receiver; third-party accounts remain to be validated.

For local browser automation, install Chromium from the repository for the exact Playwright version used to run Brilliant:

```sh
uv run --with playwright==1.66.1 python -m playwright install chromium
uv run --with playwright==1.66.1 brilliant --approve automation browser report.html "article h2"
```

The browser uses an offline context with page JavaScript disabled. It returns title, count, and up to twenty 500-character text matches. It does not reuse sessions or submit forms.

## Design References Consulted on December 27, 2026

- [Actual Budget importing](https://actualbudget.org/docs/transactions/importing/) for distinguishing bank formats and handling duplicates.
- [Twenty opportunity stages](https://docs.twenty.com/pt/user-guide/views-pipelines/how-tos/set-up-a-sales-pipeline) for separating sales data from accounting.
- [Crossref REST](https://www.crossref.org/documentation/retrieve-metadata/rest-api/access-and-authentication/) for public bibliographic lookups.
- [RFC 5545](https://www.rfc-editor.org/rfc/rfc5545.html) for events, UTC, and UTF-8 line folding.
- [n8n](https://docs.n8n.io/) and [Activepieces](https://www.activepieces.com/pieces/webhook) for approval-gated event exchange.
