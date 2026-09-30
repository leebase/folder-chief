---
type: decision
job: decision-partner
observed_at: YYYY-MM-DDTHH:MM:SS±HH:MM
updated: YYYY-MM-DD
as_of: YYYY-MM-DD
claim_status: draft
outcome: done | partial | blocked
sources:
  - conversation: {owner statement recorded below}
  - {inspected local path; source date or unknown}
tags: [decision]
---
# Decision: {Title}

## Recommendation
{Lead with recommended choice and rationale; conditional when premises are uncertain. Recommendation is not owner adoption}

## Request and owner statements
{Original request, constraints and owner wording; record explicit choice only if stated}

## Facts, source claims and assumptions
- **Owner facts:** {Explicit statements and their source}
- **Inspected sources:** {Actually opened paths, relevant dates or unknown, and attributed claims}
- **Independent checks:** {Evidence checked beyond reading claims, or none}
- **Assumptions / unknowns / contradictions:** {Unverified premises and conflicting sourced statements}

## Options and trade-offs
| Option | Pros | Cons / Risks |
|---|---|---|
| {Option A} | {Pros} | {Cons / Risks} |
| {Option B} | {Pros} | {Cons / Risks} |

## Owner choice
{Unknown / not yet decided unless explicitly stated; quote and source adoption. Default record stays draft; current requires explicit sourced owner adoption}

## Next action
{One concrete in-folder proposal; not an owner commitment unless explicitly accepted}

## Review trigger
{Event or metric for revisiting; use a date only when supplied by owner}

## Prior-premise comparison
{Link/date of actually opened prior result, stale claims and changed premises; otherwise no inspected prior result, no comparison}

## Outcome and persistence
{Why done/partial/blocked; authoritative path; actual owner/product recall status and exact failed command/retry, if any}
