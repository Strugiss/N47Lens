# Security

## Supported versions

| Version | Supported |
|---|---|
| 0.1.x | yes |
| < 0.1 | no |

## Reporting a vulnerability

Do not open a public issue for a security problem. Contact the maintainer
through the repository security advisory page:

https://github.com/Strugiss/N47Lens/security/advisories/new

Include the version, the affected command, a minimal reproduction and the
impact. Do not include real tokens in the report.

## Token handling

- Tokens are read from environment variables or a local `.env`.
- They are never printed and never written into the report.
- The tool is read-only on every remote service.
- If a token leaks, revoke it immediately on GitHub and replace it.
