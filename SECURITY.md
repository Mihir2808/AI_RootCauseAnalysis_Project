# Security Policy

## Public repository rules

This repository is intended for **public GitHub sharing**. Do not commit:

- `.env` or any file containing API keys, tokens, or passwords
- Internal company URLs, hostnames, or email domains
- Real subscriber identifiers, customer data, or production log exports
- Database connection strings or credentials

## Safe defaults

- Copy `.env.example` to `.env` locally and add your private credentials there
- Use `LLM_PROVIDER=mock` for offline demos and CI
- All logs under `tests/logs/` and `data/sample_logs/` are **synthetic demo data**

## Before pushing to GitHub

Run:

```powershell
.\scripts\verify_no_secrets.ps1
```

If the script reports issues, fix them before publishing.

## Reporting

If you discover sensitive data in this repository, open a private issue or contact the maintainer immediately.
