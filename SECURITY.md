# Security Policy

## Supported versions

Fixes go into a new release of the latest minor version. They are not backported.

| Version | Supported |
|---|---|
| 0.3.x | Yes |
| 0.2.x | No: upgrade to 0.3.x |
| 0.1.x | No: upgrade to 0.3.x. 0.1.x sent a tool's exception text to the caller (#5) and ran tools on non-object `args` (#4) |

## Before reporting: what is by design

- **No `token_validator` means dev mode: every request is accepted.** That is documented
  (README, "Production authentication warning"; `docs/governance/TECH_DEBT.md`
  TD-A2A-003), not a vulnerability. A server exposed without one is misconfigured.
- **The Agent Card at `/.well-known/agent-card.json` is public**, as A2A 1.0 requires.

A way around `token_validator` when it *is* set, a tool's exception text reaching a
caller without `ToolError` or `expose_tool_errors`, or a tool running on a request the
adapter should refuse, is a vulnerability: please report it.

## Reporting a vulnerability

Please **do not** open a public GitHub issue for security vulnerabilities.

Report security issues privately to: **shawnknight@the-master-plan.com**

Include:
- Description of the vulnerability
- Steps to reproduce
- Potential impact
- Any suggested fix (optional)

You will receive a response within 72 hours. If confirmed, a fix release
will be prepared and you will be credited in the changelog (unless you prefer
to remain anonymous).
