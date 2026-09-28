#!/usr/bin/env python3
"""Render the combined CTF writeup as a static blog for GitLab Pages.

Reads the markdown writeups and emits self-contained HTML pages into public/.
"""
import html
import os
import re
import sys
from datetime import date

try:
    import markdown
except ImportError:
    print("markdown package missing", file=sys.stderr)
    sys.exit(1)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

POSTS = [
    # (slug, title, subtitle, source path)
    ("complete-writeup", "The Complete CTF-SanBox Writeup Collection",
     "~90 challenges, 10 competitions — how each one was solved",
     "CTF_SANDBOX_COMPLETE_WRITEUP.md"),
    ("cscv-2026", "CSCV 2026 — Full Writeup",
     "8 solved challenges, problem → thinking → steps",
     "CSCV-2026/WRITEUP_ALL_CHALLENGES.md"),
]

CSS = """
:root { --fg:#e6e6e6; --bg:#14161a; --muted:#9aa0a6; --accent:#fc6d26; --card:#1d2026; }
* { box-sizing:border-box; }
body { margin:0; font-family:-apple-system,'Segoe UI',Roboto,Ubuntu,sans-serif;
       background:var(--bg); color:var(--fg); line-height:1.7; }
header.site { padding:2.5rem 1.5rem 1.5rem; border-bottom:1px solid #2a2d33; }
header.site h1 { margin:0 0 .3rem; font-size:1.6rem; }
header.site h1 a { color:var(--accent); text-decoration:none; }
header.site p { margin:0; color:var(--muted); }
main { max-width:900px; margin:0 auto; padding:1.5rem; }
.post-list { list-style:none; padding:0; }
.post-list li { margin:0 0 1rem; }
.post-card { display:block; background:var(--card); border:1px solid #2a2d33;
             border-radius:10px; padding:1.2rem 1.4rem; text-decoration:none; }
.post-card:hover { border-color:var(--accent); }
.post-card h2 { margin:0 0 .3rem; font-size:1.2rem; color:var(--fg); }
.post-card p { margin:0; color:var(--muted); font-size:.95rem; }
article h1 { font-size:1.5rem; }
article h2 { margin-top:2.2rem; border-bottom:1px solid #2a2d33; padding-bottom:.3rem; }
article h3 { margin-top:1.6rem; }
article a { color:var(--accent); }
article code { background:#22252b; padding:.1em .35em; border-radius:4px;
              font-size:.9em; }
article pre { background:#22252b; padding:1rem; border-radius:8px;
             overflow-x:auto; border:1px solid #2a2d33; }
article pre code { background:none; padding:0; }
article table { border-collapse:collapse; width:100%; margin:1rem 0; display:block;
               overflow-x:auto; }
article th, article td { border:1px solid #2a2d33; padding:.45rem .7rem;
                        text-align:left; }
article th { background:#22252b; }
article blockquote { border-left:3px solid var(--accent); margin:1rem 0;
                    padding:.2rem 1rem; color:var(--muted); }
.back { display:inline-block; margin-bottom:1.2rem; color:var(--muted);
        text-decoration:none; }
footer.site { max-width:900px; margin:2rem auto; padding:1rem 1.5rem;
             border-top:1px solid #2a2d33; color:var(--muted); font-size:.85rem; }
"""


def render_markdown(path: str) -> str:
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        text = f.read()
    return markdown.markdown(text, extensions=["tables", "fenced_code", "toc"])


def page(title: str, body: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<style>{CSS}</style></head>
<body>
<header class="site"><h1><a href="index.html">CTF-SanBox Blog</a></h1>
<p>Writeups from 10 competitions — how each challenge was actually solved.</p></header>
<main>
{body}
</main>
<footer class="site">Generated {date.today().isoformat()} — CTF-SanBox workspace</footer>
</body></html>"""


def main() -> None:
    out = os.path.join(ROOT, "public")
    os.makedirs(out, exist_ok=True)

    # index
    items = []
    for slug, title, subtitle, _ in POSTS:
        items.append(
            f'<li><a class="post-card" href="{slug}.html">'
            f"<h2>{html.escape(title)}</h2><p>{html.escape(subtitle)}</p></a></li>"
        )
    with open(os.path.join(out, "index.html"), "w", encoding="utf-8") as f:
        f.write(page("CTF-SanBox Blog",
                     '<ul class="post-list">' + "\n".join(items) + "</ul>"))

    # posts
    for slug, title, _, src in POSTS:
        body = f'<a class="back" href="index.html">&larr; All posts</a>' \
               f"<article>{render_markdown(src)}</article>"
        with open(os.path.join(out, f"{slug}.html"), "w", encoding="utf-8") as f:
            f.write(page(title, body))
        print(f"rendered {slug}.html ({os.path.getsize(os.path.join(out, slug + '.html'))} bytes)")

    print("blog build complete")


if __name__ == "__main__":
    main()
