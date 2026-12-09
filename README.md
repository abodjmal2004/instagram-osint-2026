<p align="center"><img src="assets/banner.png" alt="instagram-osint-2026" width="100%"></p>

# Instagram OSINT in 2026: why the old tools died, and what replaced them

[![CI](https://github.com/abodjmal2004/instagram-osint-2026/actions/workflows/ci.yml/badge.svg)](https://github.com/abodjmal2004/instagram-osint-2026/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/Python-3.9+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> Field notes and a working script for Instagram profile OSINT in 2026 — what broke, what it costs, and the one approach that still returns data.

I spent an evening trying to get a handful of the classic Instagram OSINT tools working again. Every single one failed the same way — and the reason turned out to be more interesting than the fix.

## What broke

The old generation of tools (the ones with 15k+ stars, still linked in every "awesome-osint" list) all relied on the same two things:

1. A logged-in Instagram session (`sessionid` cookie), and
2. Undocumented private endpoints like `web_profile_info` and `users/{id}/info`.

Both are dead now:

```
GET /api/v1/users/web_profile_info/?username=...
→ 404  "not-logged-in"

GET /api/v1/users/{id}/info/
→ 429 / 403
```

A valid `sessionid` still authenticates you to the **web** app — you can browse the site fine — but it no longer authorizes the **private mobile API** those tools call. So you get the worst possible outcome: the login "succeeds", then every request returns `401 Unauthorized` or `login_required`.

That's why so many of these scripts look alive (they install, they log in, they print a success message) but return nothing useful.

## What I tried

| Approach | Result |
|---|---|
| Direct credential login (`instagrapi`) | `ClientNeedsUpgradeError` / "out of date" — IG blocks it from datacenter IPs |
| `sessionid` import into `instagrapi` 3.x | Login OK, then `401` on every GraphQL call |
| Public web endpoints | `404 not-logged-in` |
| Paid REST API (HikerAPI) | Works |

The `sessionid` path is the sneaky one. It passes validation and then fails silently downstream, which is a miserable debugging experience.

## The working approach

A REST API that returns the same shapes the old scrapers used to parse:

```python
from hikerapi import Client

cl = Client(token="YOUR_TOKEN")

r = cl.user_by_username_v2(username="some_account")
u = r["user"]

print(u["full_name"], u["follower_count"], u["is_private"])
```

And the part that actually mattered — the "about this account" data the app only shows you in the UI:

```python
about = cl.user_about_v1(user_id=u["pk"])
# country of registration, account creation date, username change history
```

That last one is genuinely hard to get any other way.

## The billing model (this is the important bit)

Pay-per-request, not a subscription:

- $1 per 1,000 requests on the entry tier
- $0.60 per 1,000 at higher balance tiers
- Balance never expires, no recurring charge
- 100 free requests on signup

Two things to know before you build on it:

**1. Successful 4xx responses are billable.** Their FAQ is explicit: 200, 400, 403 and 404 all count. If you're probing a private account and every follower request returns 403, you're paying to be told no. Cache aggressively, don't retry in loops.

**2. Test your key before writing the integration.** I burned 20 minutes debugging my own code before realising the response was:

```json
{"state": false, "error": "Top up your account", "exc_type": "InsufficientFunds"}
```

The client library returns that as a normal dict, not an exception. Check `response.get("state") is False` on every call or you'll chase ghosts.

## Cost reality check

A full profile dossier — profile, about, highlights, recent media, stories — is 4–6 requests. Well under a cent. The break-even against a monthly subscription is somewhere north of a few thousand requests, so at high volume do the maths.

For recurring work at scale I'd still self-host. But for "I need this data now and I don't want to maintain a scraping stack that breaks every three weeks", paying a fraction of a cent per call is the honest answer.

## What's in here

| File | What it is |
| --- | --- |
| `dossier.py` | A ~100-line script that pulls a profile, its "about this account" data, highlights, recent media, and stories into one JSON file. |
| `README.md` | This article: the failure analysis, the billing traps, and the reasoning behind the approach. |
| `requirements.txt` | The single client dependency. |
| `ruff.toml` | Lint configuration used by CI. |

The script is deliberately small: every endpoint goes through one `call()` helper that treats `{"state": false}` as a failure instead of a result, so a bad key or an empty balance is reported rather than silently swallowed.

```text
dossier.py                 # entry point: python dossier.py <username>
requirements.txt           # hikerapi client
ruff.toml                  # lint rules
.github/workflows/ci.yml   # compile + lint on every push
```

## Run it

```bash
pip install -r requirements.txt
export HIKERAPI_TOKEN=your_token
python dossier.py some_username
```

Outputs `dossier_<username>.json`.

---

*Not affiliated with any of the services mentioned — this is just what worked after everything else didn't.*

---

## Contributing

If you found another endpoint that still works, a provider that is cheaper for your volume, or a failure mode I missed, open an issue — that is the whole point of writing this down. Pull requests that touch `dossier.py` should keep it dependency-light and keep the "4xx responses are billable" behaviour intact. See [CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md).

Ideas that are easy to start with are labelled [`good first issue`](https://github.com/abodjmal2004/instagram-osint-2026/labels/good%20first%20issue).

## License

MIT — see [LICENSE](LICENSE). Copyright (c) 2026 Abd Alrahman Shohada.

Use this only on accounts and data you have a lawful basis to collect. Not affiliated with Instagram, Meta, or any of the services mentioned.
