# Contributing to instagram-osint-2026

This repository is a field report plus one small script. Contributions that add *evidence* are worth more than contributions that add features.

## What is useful

- **A new working endpoint or backend.** Tested, with the response shape pasted into the issue.
- **A correction.** If something in the README is outdated (an endpoint that came back, a price that changed), say so with a source.
- **Script improvements that reduce cost or confusion** — caching, a dry-run mode, clearer output on `{"state": false}`.

## What is not

- Scrapers that depend on a logged-in `sessionid` and break in three weeks.
- Anything that targets private accounts, doxxing, or bulk collection of people who did not consent. Those pull requests will be closed without discussion.
- Committed output files (`dossier_*.json`) or API tokens. Both are git-ignored — keep it that way.

## Workflow

```bash
git clone https://github.com/abodjmal2004/instagram-osint-2026.git
cd instagram-osint-2026
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt ruff
ruff check .
```

You need your own provider token to run `dossier.py` end to end:

```bash
export HIKERAPI_TOKEN=your_token
python dossier.py some_public_account
```

Remember that **4xx responses are billable** on most providers — do not loop retries while testing.

## Pull requests

- [ ] `ruff check .` passes (CI runs it on every push)
- [ ] No tokens, real dossiers, or personal data in the diff
- [ ] README updated if behaviour, cost, or the failure analysis changes
- [ ] Commits use [Conventional Commits](https://www.conventionalcommits.org/)

## Code of Conduct

By participating you agree to follow the [Code of Conduct](CODE_OF_CONDUCT.md).
