# API checks

A checklist for cases that run against an HTTP API. Take the items that the change can affect, and turn each into a step with an expected result. Rules of execution: `.claude/skills/test-feature/references/verification-rules.md`.

## Status codes

- Success codes match the action: created, accepted, no content, not only "200 for everything".
- Client errors are 4xx with a reason; a 5xx on bad input is a defect.
- The usual set, each where it applies: bad or missing body (400/422), no credentials (401), not allowed (403), unknown id (404), conflict with the current state (409), unsupported method or media type (405/415).
- An unknown id and a foreign id (another customer's object) do not leak which one it is, where that matters.

## Contract

- The response has the documented fields, types and formats: dates, money (decimal places, currency), enums, nullability.
- Compare with the specification when the repo has one (OpenAPI, GraphQL schema, contract tests), and with what the real client reads.
- New fields are additive. A removed or renamed field, a changed type or a new required request field breaks old clients: a finding even when the ticket asked for it.
- Empty collections are `[]`, not `null` or a missing field, unless the contract says otherwise.
- Error responses have one stable shape: a machine-readable code and a human message.

## Authentication and roles

- No token, a broken token, an expired token.
- Each role that may call the endpoint, and one that may not.
- Object-level access: a valid user asks for an object of another user or tenant by its id. This is the most common serious defect in an API.
- Fields that only some roles may see or change: check the response and a write attempt.

## Input validation

- Required fields missing; wrong types; empty string versus null versus absent.
- Boundaries of numbers, lengths, dates, list sizes.
- Unknown extra fields: ignored or rejected, as the contract says.
- Unusual but valid text: non-Latin characters, emoji, quotes, very long values.
- The error names the field and the rule. One bad field does not hide the others, when the API reports several.

## Lists: pagination, sorting, filters

- First page, a middle page, the last page, a page after the last one.
- Page size: default, maximum, over the maximum, zero, negative.
- Stable order: the same item does not appear on two pages; new items during paging do not shuffle the rest.
- Each filter alone, two together, a filter that matches nothing.
- Totals and "has more" flags match the real data.

## Idempotency and retries

- The same create request twice: one object, with an idempotency key when the API has one.
- A repeated update or delete: the same final state, a sensible code the second time.
- A retried webhook or message: handled once.
- A timeout on the client with success on the server: the retry does not duplicate.

## Rate limits and size limits

- Over the limit: 429 with the information to wait, not a 500.
- The limit is per the right subject (user, key, address) and resets.
- A body over the size limit is refused cleanly.
- Do this only on a stand where it harms nobody, and never against shared or production systems.

## Side effects

The response is one half of the result. After a mutating call read the other half:

- **Database:** the row was created or changed as expected, and nothing else was. For a refused request: nothing changed.
- **Queues and events:** the expected message was published once, with the right payload.
- **Outgoing calls:** email, webhook, a call to a payment or other provider (in a sandbox). Sent once, with the right values.
- **Caches and read models:** a read right after the write returns the new state.
- **Audit or history records**, where the product keeps them.

## Logs

- The request can be found in the application log by its id or time.
- No new errors or stack traces during a successful case.
- A refused request is logged at a sensible level, not as an unhandled error.
- No secrets or full personal data in the log.

## Saving an exchange as evidence

One text file per exchange, `evidence/<case-id>-<n>.txt`:

- first line: the case, the environment, the time in UTC, the build;
- the request: method, path, the headers that matter, the body;
- the response: status, the headers that matter, the body (cut a long body to the part that is asserted, and say that it was cut);
- **mask** the `Authorization` header, cookies, keys and personal data.

Keep the exact command (for example the curl line, with the token as a variable name) so the case can be repeated.
