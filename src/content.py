"""Grounded content model for the FULL film. Maps every factory-graph artifact (diagnosis,
architecture, technical_design, platform, economics) into a per-section storyboard. General:
reads the cache dir from env; nothing invented; € deliberately withheld (directional).
"""
from __future__ import annotations
import json, os, pathlib, re, textwrap
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from data import load_dataset, _short

CACHE = pathlib.Path(os.getenv("DATAVIZ_CACHE",
        "/mnt/projects/dev/factory-graph/runs/validation/teknon_cache"))

def _load(n): return json.loads((CACHE / f"{n}.json").read_text())
def _clean(s): return re.sub(r"\s+", " ", re.sub(r"[*`#]", "", str(s))).strip()
def wrap(s, w): return "\n".join(textwrap.wrap(_clean(s), w)) if s else ""


def build_content():
    diag = _load("diagnosis"); arch = _load("architecture"); td = _load("technical_design")
    plat = _load("platform"); eco = _load("economics")
    pains = {p["label"]: p for p in diag["pains"]}
    elems = {e["name"]: e for e in arch["elements"]}
    mods = {m["name"]: m for m in plat["modules"]}

    caps = []
    for i, t in enumerate(td["tdrs"]):
        name = t["component"]
        pl = t["painpoints"][0] if t.get("painpoints") else None
        pain = pains.get(pl, {})
        el = elems.get(name, {})
        mod = mods.get(name, {})
        # clean SLA VALUES only (no messy metric strings) from budgets + derived requirements
        sla_src = [b.get("target", "") for b in t.get("budgets", [])] + \
                  list(t.get("derived_requirements", []))
        # only real latency / throughput / availability budgets (drop days/hours/MB measurement windows)
        slapat = re.compile(r"[<>~]?\s*\d[\d.,]*\s*(?:ms|seconds|sec\b|minutes|min\b|"
                            r"%|events?\s*/\s*s(?:ec)?|s)\b", re.I)
        vals = []
        for s in sla_src:
            for m in slapat.finditer(_clean(s)):
                v = re.sub(r"\s+", " ", m.group(0)).strip()
                if v not in vals:
                    vals.append(v)
        vals.sort(key=lambda v: (0 if re.search(r"ms|second|\bs\b|min|hour", v, re.I)
                                 else 1 if "%" in v else 2))
        slas = vals[:2]
        caps.append({
            "idx": i + 1,
            "name": name,
            "short": name.replace(" System", "").replace(" Program", "").replace(" Engine", "").strip(),
            "problem": {
                "freq": int(t.get("frequency") or pain.get("frequency") or 0),
                "pain_short": _short(pl, 30) if pl else "",
                "quote": _clean(t["evidence"][0] if t.get("evidence") else
                                ((pain.get("quotes") or [""])[0])),
            },
            "solution": _clean(el.get("responsibility", "")),
            "tech": {
                "spoken": _clean(t.get("spoken_mechanism", "")),
                "uses": mod.get("uses", []),
                "slas": slas[:2],
            },
        })

    return {
        "client": os.getenv("DATAVIZ_CLIENT", "Centro Médico Teknon"),
        "reviews": int(os.getenv("DATAVIZ_REVIEWS", "630")),
        "platform_name": plat["name"],
        "positioning": _clean(plat.get("positioning", "")),
        "substrate": plat["substrate"],
        "modules": [m["name"] for m in plat["modules"]],
        "module_uses": {m["name"]: m.get("uses", []) for m in plat["modules"]},
        "caps": caps,
        "eco": {
            "uplift": eco["uplift_pct"],
            "levers": [{"name": _clean(l["name"]), "value": l["value"], "unit": _clean(l["unit"]),
                        "conf": l.get("confidence")} for l in eco["levers"]],
            "headline": _clean(eco["headline"]),
        },
        "diag": load_dataset(str(CACHE / "diagnosis.json")),
    }


if __name__ == "__main__":
    c = build_content()
    print("platform:", c["platform_name"], "| substrate:", len(c["substrate"]), "| caps:", len(c["caps"]))
    print("substrate:", c["substrate"])
    for cap in c["caps"]:
        print(f"\n[{cap['idx']}] {cap['name']}")
        print("   PROBLEM:", cap["problem"]["freq"], "reviews ·", cap["problem"]["pain_short"])
        print("   quote:", cap["problem"]["quote"][:70])
        print("   SOLUTION:", cap["solution"][:90])
        print("   TECH spoken:", cap["tech"]["spoken"][:80])
        print("   uses:", cap["tech"]["uses"], "| SLAs:", cap["tech"]["slas"])
    print("\nECO:", c["eco"]["uplift"], [l["name"] for l in c["eco"]["levers"]])
