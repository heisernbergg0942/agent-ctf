#!/usr/bin/env python3
"""Combine CNCC FirstRound and FinalRound writeups into Markdown, MMD, and PDF."""

from __future__ import annotations

import os
import re
from html import escape
from pathlib import Path

import markdown
from weasyprint import HTML

ROOT = Path("/home/kali/Documents/CNCC-2026")
OUT = ROOT / "FinalRound/WriteUP"
MD = OUT / "MPTC_CTF_Combined_Writeups.md"
MMD = OUT / "MPTC_CTF_Combined_Writeups.mmd"
PDF = OUT / "MPTC_CTF_Combined_Writeups.pdf"
DIAGRAM_DIR = OUT / "diagrams"
LEGACY = ROOT / "FirstRound/WriteUP/final_combined_writeup.md"
FIRST_DRAFT = OUT / "_build/first_round.md"
FINAL_DRAFT = OUT / "_build/final_round.md"

ENRICHED_DRAFTS = {
    "First Round": (FIRST_DRAFT, ["Apsara PhotoBomb", "Curve Collapse", "DESRemix", "Rainbow Box", "Twin Polaroids"]),
    "Final Round": (FINAL_DRAFT, ["BeyondTheBoundary", "BEAM", "CEO", "CyberCafe", "KylianDictator", "OVERCLOCK", "SecureEnough", "YamalBio"]),
}


def source_files(round_name: str) -> list[Path]:
    root = ROOT / round_name
    paths = []
    for path in root.rglob("*"):
        lowered = path.name.lower()
        if not path.is_file() or "writeup" not in lowered or path.suffix.lower() != ".md":
            continue
        if "WriteUP" in path.parts or "SivGech" in path.parts:
            continue
        if path.as_posix().endswith("Ghost_Command_level2/writeup.md"):
            continue
        paths.append(path)
    return sorted(paths)


def title_for(path: Path) -> str:
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("# "):
            raw = line[2:].strip().replace("—", "-")
            return {
                "ZaWarudo - Writeup": "ZaWarudo",
                "Ghost Command Level 2 - Writeup": "Ghost Command Level 2",
                "Trakoun Financial Incident - Full Writeup": "Trakoun Financial Incident",
                "Beyond The Boundary": "BeyondTheBoundary",
                "The Great Pivot - concise pwn notes": "NEw",
                "Domain Expansion": "Domain",
                "BEAM - Full Writeup": "BEAM",
                "Kylian Dictator": "KylianDictator",
                "OVERCLOCK - Cyber Café": "OVERCLOCK",
                "Secure Enough": "SecureEnough",
                "YamalBio / News Challenge Writeup": "YamalBio",
            }.get(raw, raw)
    return path.parent.name


def category_for(path: Path) -> str:
    parts = set(path.parts)
    if "Crypto" in parts:
        return "Crypto"
    if "PWN" in parts:
        return "PWN"
    if "Web" in parts:
        return "Web"
    if "Team_Work" in parts:
        return "Team Work"
    if "ReverseEnginner" in parts:
        return "Reverse Engineering"
    return "Forensics"


def strip_front_matter(text: str) -> str:
    text = re.sub(r"\A---\s*\n.*?\n---\s*\n", "", text, flags=re.DOTALL)
    text = re.sub(r"(?ms)^---\s*\ntitle:.*?^---\s*(?:\n|$)", "", text)
    return re.sub(r"(?mi)^date:\s*.*\n", "", text)


def extract_draft_section(path: Path, title: str, titles: list[str]) -> str:
    text = path.read_text(encoding="utf-8")
    start = text.find(f"# {title}\n")
    if start < 0:
        raise ValueError(f"Missing enriched section {title} in {path}")
    following = [text.find(f"# {other}\n", start + 2) for other in titles if other != title]
    following = [position for position in following if position >= 0]
    return text[start:min(following) if following else len(text)].strip()


def rel(path: Path) -> str:
    return Path(os.path.relpath(path, OUT)).as_posix()


def pathway_diagram(filename: str, panels: list[tuple[str, str, list[str]]]) -> Path:
    """Create a compact, evidence-neutral map of common CTF solve paths."""
    DIAGRAM_DIR.mkdir(parents=True, exist_ok=True)
    panel_width, panel_height, gap = 368, 384, 18
    document_width = panel_width * 3 + gap * 4
    elements = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{document_width}" height="440" viewBox="0 0 {document_width} 440">',
        '<defs><marker id="arrow" markerWidth="9" markerHeight="9" refX="8" refY="4.5" orient="auto"><path d="M0,0 L9,4.5 L0,9 z" fill="#2f6f7e"/></marker></defs>',
        '<rect width="100%" height="100%" rx="18" fill="#fff9f0"/>',
    ]
    for index, (title, color, steps) in enumerate(panels):
        x, y = gap + index * (panel_width + gap), 24
        elements += [
            f'<rect x="{x}" y="{y}" width="{panel_width}" height="{panel_height}" rx="18" fill="#ffffff" stroke="{color}" stroke-width="3"/>',
            f'<text x="{x + 22}" y="{y + 38}" font-family="DejaVu Sans, sans-serif" font-size="23" font-weight="700" fill="{color}">{escape(title)}</text>',
        ]
        positions = [(x + 24, y + 74), (x + 198, y + 74), (x + 198, y + 210), (x + 24, y + 210)]
        for step_index, (step, (box_x, box_y)) in enumerate(zip(steps, positions)):
            elements += [
                f'<rect x="{box_x}" y="{box_y}" width="146" height="76" rx="12" fill="#f6fbfb" stroke="#b9d8d8" stroke-width="1.5"/>',
                f'<text x="{box_x + 73}" y="{box_y + 31}" text-anchor="middle" font-family="DejaVu Sans, sans-serif" font-size="13" font-weight="600" fill="#23323b">{escape(step)}</text>',
            ]
            if step_index < 3:
                start_x, start_y = box_x + 146, box_y + 38
                next_x, next_y = positions[step_index + 1]
                if step_index == 1:
                    start_x, start_y, next_x, next_y = box_x + 73, box_y + 76, next_x + 73, next_y
                elif step_index == 2:
                    start_x, start_y, next_x, next_y = box_x, box_y + 38, next_x + 146, next_y + 38
                elements.append(f'<path d="M {start_x} {start_y} L {next_x} {next_y}" stroke="#2f6f7e" stroke-width="3" fill="none" marker-end="url(#arrow)"/>')
        elements.append(f'<text x="{x + 22}" y="{y + 350}" font-family="DejaVu Sans, sans-serif" font-size="13" fill="#65747c">Start small, prove one primitive, then recover the flag.</text>')
    elements.append('</svg>')
    path = DIAGRAM_DIR / filename
    path.write_text("\n".join(elements), encoding="utf-8")
    return path


def build_diagrams() -> None:
    pathway_diagram("web-crypto-pwn-pathways.svg", [
        ("Web", "#176b78", ["Map routes", "Find trust gap", "Prove impact", "Read flag"]),
        ("Crypto", "#8f4f1f", ["Inspect values", "Spot weakness", "Recover key", "Decode flag"]),
        ("PWN", "#805a9e", ["Check protections", "Gain leak", "Control flow", "Print flag"]),
    ])
    pathway_diagram("reverse-forensics-team-pathways.svg", [
        ("Reverse", "#176b78", ["Triage binary", "Locate checker", "Invert logic", "Verify input"]),
        ("Forensics", "#8f4f1f", ["Preserve evidence", "Extract artifacts", "Correlate clues", "Recover flag"]),
        ("Team Work", "#805a9e", ["Split artifacts", "Share findings", "Chain primitives", "Confirm flag"]),
    ])


def rewrite_images(text: str, origin: Path) -> str:
    def replace(match: re.Match[str]) -> str:
        alt, target = match.group(1), match.group(2)
        if re.match(r"(?:https?:|data:|#)", target):
            return match.group(0)
        image = (origin.parent / target).resolve()
        return f"![{alt}]({rel(image)})" if image.exists() else match.group(0)
    return re.sub(r"!\[([^]]*)\]\(([^)]+)\)", replace, text)


def redact(text: str) -> str:
    text = text.replace("BeamShare2026!", "[REDACTED]")
    return re.sub(r"(?mi)^(\s*password\s*=\s*)[^\n]+$", r"\1[REDACTED]", text)


def promote_internal_headings(text: str, chapter_heading: str) -> str:
    """Place imported source sections below the book's category/chapter hierarchy."""
    fenced = False
    result = []
    for line in text.splitlines():
        if line.strip().startswith("```"):
            fenced = not fenced
        if not fenced and line != chapter_heading:
            match = re.match(r"^(#{1,4})(\s+.*)$", line)
            if match:
                line = "#" * min(len(match.group(1)) + 2, 6) + match.group(2)
        result.append(line)
    return "\n".join(result)


def chapter(path: Path, index: int, enriched: tuple[Path, list[str]] | None = None) -> tuple[str, str]:
    title = title_for(path)
    if enriched:
        draft_path, draft_titles = enriched
        text = strip_front_matter(extract_draft_section(draft_path, title, draft_titles))
        origin = draft_path
        source_note = (
            f"Normalized evidence: [{draft_path.relative_to(ROOT)}]({rel(draft_path)})  \n"
            f"Original source: [{path.relative_to(ROOT)}]({rel(path)})"
        )
    else:
        text = strip_front_matter(path.read_text(encoding="utf-8"))
        origin = path
        source_note = f"Original evidence: [{path.relative_to(ROOT)}]({rel(path)})"
    chapter_heading = f"### {index}. {title}"
    text = re.sub(r"^# .*$", chapter_heading, text, count=1, flags=re.MULTILINE)
    text = promote_internal_headings(rewrite_images(redact(text), origin), chapter_heading)
    text += f"\n\n> {source_note}\n\n---\n"
    return title, text


def legacy_chapter(title: str, index: int) -> tuple[str, str]:
    text = LEGACY.read_text(encoding="utf-8")
    found = re.search(rf"^### \d+\. {re.escape(title)}\s*$", text, re.MULTILINE)
    if not found:
        raise ValueError(f"Missing legacy source for {title}")
    next_heading = re.search(r"^### \d+\. ", text[found.end():], re.MULTILINE)
    end = found.end() + next_heading.start() if next_heading else len(text)
    section = text[found.start():end].strip()
    chapter_heading = f"### {index}. {title}"
    section = re.sub(r"^### \d+\. .*$", chapter_heading, section, count=1, flags=re.MULTILINE)
    section = promote_internal_headings(rewrite_images(redact(section), LEGACY), chapter_heading)
    section += f"\n\n> Original evidence: [{LEGACY.relative_to(ROOT)}]({rel(LEGACY)})\n\n---\n"
    return title, section


def cybercafe_chapter(index: int) -> tuple[str, str]:
    text = FINAL_DRAFT.read_text(encoding="utf-8")
    start = text.find("# CyberCafe\n")
    end = text.find("# KylianDictator\n", start)
    if start < 0 or end < 0:
        raise ValueError("Missing CyberCafe source in FinalRound draft")
    section = strip_front_matter(text[start:end].strip())
    chapter_heading = f"### {index}. CyberCafe"
    section = re.sub(r"^# CyberCafe$", chapter_heading, section, count=1, flags=re.MULTILINE)
    section = promote_internal_headings(rewrite_images(redact(section), FINAL_DRAFT), chapter_heading)
    section += f"\n\n> Original evidence: [{FINAL_DRAFT.relative_to(ROOT)}]({rel(FINAL_DRAFT)})\n\n---\n"
    return "CyberCafe", section


def part(name: str, sources: list[Path], extras: list[str]) -> str:
    round_key = "First Round" if "First" in name else "Final Round"
    draft_path, draft_titles = ENRICHED_DRAFTS[round_key]
    candidates = [("enriched" if title_for(path) in draft_titles else "source", path, category_for(path)) for path in sources]
    extra_categories = {"Angry Employee": "Web", "Can see, Can't have": "Web", "Cake": "Forensics"}
    candidates += [("legacy", title, extra_categories[title]) for title in extras]
    if name.endswith("Final Round"):
        candidates.append(("cybercafe", FINAL_DRAFT, "Web"))
    category_order = {"Crypto": 1, "Web": 2, "PWN": 3, "Reverse Engineering": 4, "Forensics": 5, "Team Work": 6}
    candidates.sort(key=lambda item: (category_order[item[2]], str(item[1]).lower()))
    rendered: list[tuple[str, str, str]] = []
    for index, (kind, value, category) in enumerate(candidates, 1):
        if kind == "source":
            title, text = chapter(value, index)
        elif kind == "enriched":
            title, text = chapter(value, index, (draft_path, draft_titles))
        elif kind == "legacy":
            title, text = legacy_chapter(value, index)
        else:
            title, text = cybercafe_chapter(index)
        rendered.append((title, category, text))
    contents = ["| # | Challenge | Category |", "|---:|---|---|"]
    contents += [f"| {number} | {title} | {category} |" for number, (title, category, _) in enumerate(rendered, 1)]
    body = []
    current_category = ""
    for _, category, text in rendered:
        if category != current_category:
            current_category = category
            body.append(f"## {category}")
        body.append(text)
    return f"# Part {name}\n\n## Contents\n\n" + "\n".join(contents) + "\n\n" + "\n\n".join(body), rendered


CSS = """
@page { size: A4; margin: 18mm 15mm; background: #fff9f0; @bottom-center { content: counter(page); color: #8f4f1f; font-size: 9pt; } }
body { color: #293845; font-family: DejaVu Sans, sans-serif; font-size: 9.7pt; line-height: 1.52; }
h1 { color: #8f4f1f; font-size: 25pt; margin: 0 0 18pt; page-break-before: always; letter-spacing: 0.2pt; }
h1:first-of-type { page-break-before: avoid; }
h2 { color: #176b78; font-size: 16pt; margin: 24pt 0 10pt; padding-bottom: 4pt; border-bottom: 1.2pt solid #edc77e; page-break-after: avoid; }
h3 { color: #304f5c; font-size: 12.5pt; margin: 18pt 0 8pt; page-break-after: avoid; }
h4 { color: #805a9e; font-size: 10.5pt; margin: 13pt 0 5pt; page-break-after: avoid; }
code { background: #fff0d8; color: #5d3520; border-radius: 3pt; padding: 1pt 3pt; font-family: DejaVu Sans Mono, monospace; font-size: 8pt; }
pre { background: #263741; color: #fffaf1; border-radius: 7pt; padding: 10pt; white-space: pre-wrap; font-size: 7.8pt; line-height: 1.34; page-break-inside: avoid; }
pre code { background: transparent; color: inherit; padding: 0; }
blockquote { border-left: 4pt solid #e29554; background: #fff0d8; border-radius: 0 6pt 6pt 0; margin: 12pt 0; padding: 8pt 11pt; color: #5d3520; }
table { border-collapse: collapse; width: 100%; font-size: 8.3pt; box-shadow: 0 2pt 7pt rgba(111, 74, 39, 0.09); }
th { background: #176b78; color: #fffdf7; text-align: left; }
th, td { border: 0.5pt solid #dfcdb5; padding: 5.5pt; vertical-align: top; }
tr:nth-child(even) { background: #fff3df; }
img { display: block; max-width: 100%; max-height: 155mm; margin: 12pt auto; object-fit: contain; border-radius: 7pt; box-shadow: 0 2pt 8pt rgba(111, 74, 39, 0.14); }
img[alt="Webshell confirms root RCE"], img[alt="Flag read via webshell"] { max-width: 58%; }
hr { border: 0; border-top: 1pt solid #edc77e; margin: 22pt 0; }
"""


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    build_diagrams()
    first, first_chapters = part("I - First Round", source_files("FirstRound"), ["Angry Employee", "Can see, Can't have", "Cake"])
    final, final_chapters = part("II - Final Round", source_files("FinalRound"), [])
    book = "\n".join([
        "---",
        'title: "CNCC 2026 Combined CTF Writeups"',
        'ctf: "CNCC 2026"',
        'scope: "FirstRound and FinalRound"',
        "---",
        "",
        "# CNCC 2026 Combined CTF Writeups",
        "",
        "This book combines every available FirstRound and FinalRound challenge writeup. It preserves existing evidence and verification language, redacts known login passwords outside CTF flags, and omits the requested excluded challenge. No date metadata is included.",
        "",
        "## How the challenges generally work",
        "",
        "These maps are a friendly guide to the recurring solve patterns in this book. The chapters that follow provide the challenge-specific evidence, commands, and verification notes.",
        "",
        "![Web, Crypto, and PWN challenge pathways](diagrams/web-crypto-pwn-pathways.svg)",
        "",
        "![Reverse, Forensics, and Team Work challenge pathways](diagrams/reverse-forensics-team-pathways.svg)",
        "",
        first,
        "",
        final,
        "",
        "# Verification status guide",
        "",
        "- verified solved: a reproducible solver, binary verification, or platform proof confirms the flag.",
        "- probably solved but needs proof: strong artifacts exist but no fresh rerun or platform proof is available.",
        "- partial: meaningful analysis or exploitation exists without a final competition flag.",
        "- not solved: no current recovery path exists.",
        "- decoy/stale artifact: a local flag-like file is not trusted as final proof.",
        "",
    ])
    MD.write_text(book, encoding="utf-8")
    MMD.write_text(book, encoding="utf-8")
    pdf_markdown = re.sub(r"\A---\s*\n.*?\n---\s*\n", "", book, flags=re.DOTALL)
    html = markdown.markdown(pdf_markdown, extensions=["fenced_code", "tables", "toc", "sane_lists"])
    HTML(string=f"<html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{html}</body></html>", base_url=str(OUT)).write_pdf(PDF)
    print(f"[+] Chapters: {len(first_chapters) + len(final_chapters)}")
    print(f"[+] Markdown: {MD}")
    print(f"[+] MMD: {MMD}")
    print(f"[+] PDF: {PDF}")


if __name__ == "__main__":
    main()
