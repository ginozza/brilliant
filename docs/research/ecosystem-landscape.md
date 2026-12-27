# Ecosystem Landscape and Adoption Limits

Primary sources consulted on December 27, 2026. Recommendations are by Brilliant.

Listed capabilities come from maintainer documentation and repositories. Brilliant's local tests provide independent evidence only for the tested contracts. Providers were not benchmarked against each other, nor were external repositories audited in full.

## Business and Operations

For demand research, start with dated interview quotes, current alternatives, observed prices, and an upfront conversion threshold. Keep hypotheses in the PRD and tie experiments to a deliverable. [Plane](https://github.com/makeplane/plane) supports self-hosted planning; [Linear](https://linear.app/developers/graphql) offers GraphQL when hosted management is preferred. [Twenty](https://github.com/twentyhq/twenty) models sales relationships and pipeline stages outside the task tracker.

For SaaS, separate acquisition by channel and SEO page, cohort activation, conversion, support, and churn. [PostHog](https://github.com/PostHog/posthog) covers product analytics. [Metabase](https://github.com/metabase/metabase) queries business data with read-only access; avoid sending PII or raw ticket text. For orders, inventory, and accounting, compare modules and operating cost between [Odoo](https://github.com/odoo/odoo) and [ERPNext](https://github.com/frappe/erpnext), and validate country-specific accounting localization before adopting. Keep a procedure with owner, deadline, and evidence for every change. Brilliant leaves ERP, CRM, and billing out of the default install.

## Household Economics

[Actual Budget](https://github.com/actualbudget/actual) prioritizes local budgeting. [Firefly III](https://github.com/firefly-iii/firefly-iii) offers self-hosted financial management. [Maybe](https://github.com/maybe-finance/maybe) has been archived since July 2025 and is excluded. [Portfolio Performance](https://github.com/portfolio-performance/portfolio) is suitable for studying historical returns. [LibreOffice](https://www.libreoffice.org/) lets you inspect scenarios and formulas without bank access.

Recommendation for Colombia: separate personal COP income, expenses, savings, and debt installments from business accounts. Keep rate, frequency, date, currency, and source for every assumption. For dated regulatory publications, consult [Superintendencia Financiera](https://www.superfinanciera.gov.co/) and [Banco de la República](https://www.banrep.gov.co/). Do not hardcode rates in templates, and avoid extrapolating historical returns into future promises. No payments or custody.

## Research

[OpenAlex](https://developers.openalex.org/) and [Semantic Scholar](https://api.semanticscholar.org/api-docs/) locate works, identifiers, and citation links under their own quotas and auth. Keep DOIs, URLs, versions, and page numbers in [Zotero](https://www.zotero.org/support/). [Elicit](https://elicit.com/) and [NotebookLM](https://notebooklm.google/) can guide reading if uploading sources is permitted; verify every claim against the original document and record discrepancies. For reproducible data and results, use isolated [Jupyter](https://jupyter.org/) and [Quarto](https://quarto.org/) with versioned inputs and environments. An untrusted notebook can execute code.

[Obsidian](https://help.obsidian.md/) and [Logseq](https://github.com/logseq/logseq) help link notes. Always preserve source identifiers when building a graph; inferred links require review. Keep client materials in separate spaces.

## Design

[Figma](https://developers.figma.com/docs/rest-api/) extracts file data with authorization. [Penpot](https://github.com/penpot/penpot) is a self-hostable collaborative design alternative. Start with brand tokens, font licenses, grid, interactive states, and contrast; prototype extreme sizes. Export vectors with [Inkscape](https://inkscape.org/), clean photos with [GIMP](https://www.gimp.org/), and prepare product views with [Blender](https://www.blender.org/about/). Verify provenance and rights before publishing.

## Productivity and Events

[CalDAV](https://www.rfc-editor.org/rfc/rfc4791) supports interoperability and [Google Calendar](https://developers.google.com/calendar/api/guides/overview) provides a dedicated API. For work blocks, preserve timezone and UID to prevent duplicates. For study sessions, schedule review and record retrieval evidence. Sync external events only with explicit scope and conflict testing. [Node-RED](https://github.com/node-red/node-red) handles local events, while [n8n](https://github.com/n8n-io/n8n) and [Activepieces](https://github.com/activepieces/activepieces) connect SaaS tools. [Temporal](https://github.com/temporalio/temporal) offers durable execution in exchange for infrastructure. Prefer idempotent inputs, bounded retries, and approval before external side effects, and prefer APIs over browser automation with [Playwright](https://github.com/microsoft/playwright).
