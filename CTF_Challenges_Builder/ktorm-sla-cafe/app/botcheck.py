"""Lightweight, deliberately-bypassable automation friction.

This is not a security boundary -- it's a speed bump against the most
naive default-configured scripts and headless browsers, in keeping with
the challenge's stated design goal: resistant to trivial automation, not
"AI-proof." Anyone who notices they're being reset and either sets a
normal browser User-Agent header or patches `navigator.webdriver` (both
one-liners) sails past it, same as a real attacker would.

Two independent signals feed it:
  1. Server-side User-Agent sniffing, on every request.
  2. A client-side `navigator.webdriver` beacon (base.html), which catches
     Selenium/Playwright/Puppeteer-driven browsers that present an
     otherwise ordinary-looking User-Agent.

On a match, the current session's progress is wiped back to the start --
the player (or their script) has to notice and adjust, then redo the
stages. Nothing is permanently blocked.
"""
import re

_UA_PATTERNS = [
    r"python-requests",
    r"curl/",
    r"wget/",
    r"scrapy",
    r"headlesschrome",
    r"phantomjs",
    r"selenium",
    r"puppeteer",
    r"playwright",
    r"go-http-client",
    r"okhttp",
    r"axios/",
    r"node-fetch",
    r"\bbot\b",
    r"crawler",
    r"spider",
    r"^$",  # empty/missing User-Agent
]
_UA_RE = re.compile("|".join(_UA_PATTERNS), re.IGNORECASE)


def looks_automated_ua(user_agent: str) -> bool:
    return bool(_UA_RE.search(user_agent or ""))
