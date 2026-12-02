# QA notes — <product>

Durable facts for testing <product>. No secrets (variable names only), no ticket status, no history. Rules: `.claude/skills/qa-knowledge/SKILL.md`.

## Environments and how to reach them

- **<name, e.g. local>** — <purpose>. Start: `<command or pointer to the repo's CLAUDE.md>`. Address: `<host:port>`.
- **<name, e.g. shared test stand>** — <purpose, who else uses it>. Address: `<host>`. Access: <VPN, account, variable name>. Do not: <what is forbidden here, e.g. restart shared services, delete other people's data>.
- **Production** — never used for testing.

## How to check which build is deployed

- <The exact request or command, e.g. `GET /api/version`, a page footer, a container label.>
- <How to map the answer to a commit or a branch, and where the deploy history is.>

## Test accounts and data

- **<role or purpose>** — login `<test login>`, password in `<ENV_VAR_NAME>` (root `.env`).
- **<fixture, e.g. a plan, a promo code, a tenant>** — <what it is for, whether it may be changed>.

## How to create typical test data

- **<starting state, e.g. a customer with a paid order>** — <shortest reliable way: API calls, a script, an admin screen>.
- **<another state>** — <…>

## Known traps and flaky spots

- <What gives a false result, how to recognise it, what to do instead.>
- <A slow or unstable part of the stand, and the wait or check that makes it reliable.>

## Useful queries and log locations

- **<what it answers>:**
  ```sql
  <query>
  ```
- **Logs of <service>:** `<command or location>`; search by `<request id, user id>`.

## What is already automated

- `<path or suite name>` — <what it covers>. Run: `<command>`, or results at <CI location>.
- **Not automated:** <areas that are only tested by hand>.
