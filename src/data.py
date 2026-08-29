"""General data layer — turns ANY clinic's factory-graph diagnosis.json into a chart-ready
dataset. No clinic-specific logic; everything is read from the file. Grounded: every number
comes from the diagnosis, nothing invented.
"""
from __future__ import annotations
import json, pathlib


_CONN = {"&", "/", "and", "or", "in", "of", "the", "with", "a", "an", "to", "across"}

def _short(label: str, limit: int = 27) -> str:
    """General short label: accumulate words up to ~limit chars, drop trailing connectors so
    no label ends on '&', '/', 'and', etc. Clinic-agnostic."""
    label = label.replace(" and ", " & ").replace(", ", " / ")
    words, out = label.split(), []
    for w in words:
        if out and len(" ".join(out + [w])) > limit:
            break
        out.append(w)
    while out and out[-1].lower().strip("/&") in _CONN | {""}:
        out.pop()
    return " ".join(out)


def load_dataset(diagnosis_path: str) -> dict:
    d = json.loads(pathlib.Path(diagnosis_path).read_text())
    pains = []
    for p in d.get("pains", []):
        pains.append({
            "label": p["label"],
            "short": _short(p["label"]),
            "freq": int(p.get("frequency") or 0),
            "sev": float(p.get("severity_intensity") or 0.0),
            "rating": float(p["mean_rating"]) if p.get("mean_rating") is not None else None,
            "n_quotes": len(p.get("quotes", []) or []),
            "quote": (p["quotes"][0] if p.get("quotes") else ""),
            "scope": p.get("scope", ""),
        })
    pains.sort(key=lambda x: -x["freq"])
    total = sum(p["freq"] for p in pains)
    return {
        "pains": pains,
        "n_pains": len(pains),
        "total_freq": total,
        "coverage": float(d.get("coverage") or 0.0),
        "sev_min": min((p["sev"] for p in pains), default=0.0),
        "sev_max": max((p["sev"] for p in pains), default=1.0),
        "freq_max": max((p["freq"] for p in pains), default=1),
    }


if __name__ == "__main__":
    import sys
    ds = load_dataset(sys.argv[1] if len(sys.argv) > 1 else
                      "/mnt/projects/dev/factory-graph/runs/validation/teknon_cache/diagnosis.json")
    print(f"pains={ds['n_pains']} total_freq={ds['total_freq']} coverage={ds['coverage']:.3f}")
    for p in ds["pains"]:
        print(f"  {p['freq']:>3}  sev={p['sev']:.2f}  {p['short']:<26} | {p['label'][:40]}")
