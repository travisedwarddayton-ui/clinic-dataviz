"""Reusable case-study opener. The THESIS line is CONSTANT — identical on every video — and
the 'In today's case-study' lead-in is built entirely from the diagnosis cache (client name,
review count, the top recurring failures, the pain count). No clinic-specific logic; swap the
cache and the lead-in re-grounds itself. Nothing here is invented.
"""
from __future__ import annotations
import re

# The fixed thesis. Same on every case-study — do NOT template or per-clinic this line.
THESIS = ("If the purpose of a clinic is to make patients healthy, and there are failures "
          "which AI can solve, then let's connect — for what stands between this clinic and "
          "its purpose is exactly the kind of thing I build to remove.")

# Drop the scope tail of a pain label ("... in emergency care", "... across care teams") so the
# inline list reads as the problem itself, not where it happens. General, no clinic specifics.
_SCOPE = re.compile(r"\s+(?:in|across|between|among|within|throughout|due to|caused by)\s+.*$", re.I)


def _key(label: str) -> str:
    """Scope-stripped, lowercased-for-prose problem name (acronyms left untouched)."""
    s = _SCOPE.sub("", str(label)).strip()
    return s if s.isupper() else (s[0].lower() + s[1:] if s else s)


def build_opener(content: dict, top_n: int = 3) -> dict:
    """Return the opener parts for the case-study, grounded in `content` (from build_content()).

    Keys: thesis (constant), lead (data-driven sentence), failures (list), full (both joined).
    """
    client = content["client"]
    reviews = content["reviews"]
    diag = content["diag"]
    n_pains = diag["n_pains"]
    failures = [_key(p["label"]) for p in diag["pains"][:top_n]]
    fail_clause = "; ".join(failures)
    more = ", and more," if n_pains > top_n else ""
    lead = (
        f"In today's case-study, the clinic is {client}, and the failures aren't my opinion "
        f"— they're its own patients', written across {reviews} reviews. Read together they "
        f"stop being complaints and become a specification — the same problems recurring by "
        f"rule: {fail_clause}{more} across {n_pains} distinct categories. What recurs by rule "
        f"can be solved by rule, so let me show you the platform those reviews already designed."
    )
    return {"thesis": THESIS, "lead": lead, "failures": failures,
            "full": THESIS + "\n\n" + lead}


if __name__ == "__main__":
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    from content import build_content
    op = build_opener(build_content())
    print(op["full"])
