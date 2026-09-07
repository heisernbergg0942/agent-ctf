import hashlib
import os

FLAG = os.environ.get("FLAG") or "KTORM{AKGOR_JEA_RBOS_KHMER}"
APP_SECRET_KEY = os.environ.get("APP_SECRET_KEY") or os.urandom(32).hex()


def _norm(s: str) -> str:
    s = s.strip().lower()
    for prefix in ("king ", "the "):
        if s.startswith(prefix):
            s = s[len(prefix):]
    for ch in ".,!?'\"":
        s = s.replace(ch, "")
    s = " ".join(s.split())
    s = s.replace("2nd", "ii").replace(" 2", " ii")
    return s


def _accepted(*answers: str) -> set:
    return {_norm(a) for a in answers}


QUESTIONS = [
    {
        "id": "builder",
        "prompt": "Which Khmer king commissioned the construction of Angkor Wat?",
        "accepted": _accepted("Suryavarman II", "Suryavarman 2", "King Suryavarman II", "Suryavarman"),
    },
    {
        "id": "year",
        "prompt": "In what year did construction of Angkor Wat begin?",
        "accepted": _accepted("1113"),
    },
    {
        "id": "founder",
        "prompt": (
            "Which Khmer king is credited with founding the Khmer Empire and "
            "beginning the Angkor temple-building era, after proclaiming himself "
            "a universal monarch on Phnom Kulen?"
        ),
        "accepted": _accepted("Jayavarman II", "Jayavarman 2", "King Jayavarman II", "Jayavarman"),
    },
]


def check_answer(question_id: str, submitted: str) -> bool:
    for q in QUESTIONS:
        if q["id"] == question_id:
            return _norm(submitted) in q["accepted"]
    return False
