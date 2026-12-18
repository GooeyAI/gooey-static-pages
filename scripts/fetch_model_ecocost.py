#!/usr/bin/env python3
"""Save the EcoCost figures the /models/<model>/ overview pages show to language/_src/models-ecocost.json.

    pip install "ecocost==<version>"            # the version the /ecocost playground loads (ecocost/index.html)
    python3 scripts/fetch_model_ecocost.py

Run it with a Python that has the `ecocost` package (GooeyAI/ecocost) installed. The page build reads only the saved
JSON, so building and CI never need the package; re-run this when the package or models.json changes.

Every model in language/_src/models.json with an "ecocost" id gets:

  - one estimate per place it runs: models.json "runs_in" (a list of {"label", "provider"?, "region"?, "zdr"?}) or,
    when absent, the package's own default (the vendor's API for a closed model, its fallback for an open one);
  - the inputs behind the estimate (parameters or measured energy, utilisation, serving overhead, PUE, grid, water),
    each with its tier and source, for the "How we calculate EcoCost" table;
  - the record's provenance (draft or reviewed, when it was checked, when it goes stale).

A "turn" is 10,000 input and 500 output tokens, the one conversation turn the pages describe.
"""

from __future__ import annotations

import json
import pathlib
import sys
from datetime import date
from importlib.metadata import version

try:
    import ecocost
    import yaml
except ImportError:  # pragma: no cover - a message instead of a traceback
    raise SystemExit("needs the ecocost package: pip install ecocost (see this script's docstring)")

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "language" / "_src"
OUT = SRC / "models-ecocost.json"
TURN = {"input_tokens": 10_000, "output_tokens": 500}

TIER = {1: "Published", 2: "Derived", 3: "Assumed"}


def leaf(r: dict) -> dict:
    return {k: r[k] for k in ("value", "min", "max") if k in r}


def factor(f, name: str, value_text: str, sources: list[dict], proxy: bool = False) -> dict:
    tier = int(f.tier.value if hasattr(f.tier, "value") else f.tier)
    return {"name": name, "value": value_text, "tier": tier,
            "evidence": ("Derived from a proxy" if proxy and tier == 2 else TIER[tier]) + f" · tier {tier}",
            "source": f.source, "source_label": source_label(f.source, sources), "note": f.note or ""}


def source_label(url: str, sources: list[dict]) -> str:
    """A short name for a cited URL: the citation registry's title (ecocost/data/sources.yaml) when it names one
    dataset or publication, else the specific document (an arXiv id, a model card, the site's host)."""
    host = url.split("//", 1)[-1].split("/", 1)[0].removeprefix("www.")
    if host == "arxiv.org":
        return "arXiv " + url.rstrip("/").rsplit("/", 1)[-1]
    if host == "huggingface.co":
        return "Hugging Face model card"
    best = None
    for s in sources:
        for m in s.get("match", []):
            mh = m.split("/", 1)[0]
            if (url.split("//", 1)[-1].removeprefix("www.").startswith(m) or host == mh or host.endswith("." + mh)) and (
                    best is None or len(m) > len(best[0])):
                best = (m, s)
    if best and best[1]["kind"] == "dataset":
        return best[1]["title"]
    return host


def num(x: float) -> str:
    return f"{x:.3g}"


def place(model_id: str, where: dict, kb) -> dict:
    r = ecocost.estimate(model_id, provider=where.get("provider"), region=where.get("region"), **TURN)
    g = r["grid"]
    region = kb.regions[g["region"]]
    prov = kb.providers[r["provider"]]
    return {
        "label": where.get("label") or region.label,
        "zdr": bool(where.get("zdr")),
        "provider": r["provider"], "provider_label": prov.label,
        "provider_named": where.get("provider") is not None or r["provider"] != kb.fallback_provider_id,
        "region": g["region"], "region_label": region.label, "country": g["country"],
        "carbon_g": leaf(r["carbon"]), "energy_wh": leaf(r["energy"]), "water_ml": leaf(r["water"]),
        "water_dc_ml": r["water"]["data_center"]["value"], "water_pp_ml": r["water"]["power_plant"]["value"],
        "compute_h100_s": leaf(r["compute"]), "compute_method": r["compute"]["method"],
        "grid": {"ci": leaf(g["carbon_intensity"]), "mix": g["mix"], "largest": g["largest_source"], "year": g["data_year"]},
        "pue": r["energy"]["pue"], "serving_overhead": r["energy"]["serving_overhead"], "wue": r["water"]["data_center"]["wue"],
        "decode_utilization": r["compute"].get("decode_utilization"),
        "confidence": r["confidence"],
    }


def inputs(model, prov, places: list[dict], sources: list[dict], kb) -> list[dict]:
    rows = []
    a = model.active_params_b
    if a is not None:
        rng = f" ({num(a.min)}–{num(a.max)}B)" if a.min is not None and a.max is not None and a.min != a.max else ""
        rows.append(factor(a, "Active parameters", f"{num(a.value)}B{rng}", sources))
    m = model.measured_wh_per_1k_output_tokens_h100
    if m is not None:
        proxy = (m.note or "").lower().startswith("proxy")
        rows.append(factor(m, "Decode energy", f"{num(m.value)} Wh per 1k output tokens ({num(m.min)}–{num(m.max)}), H100", sources, proxy))
    d = prov.decode_utilization
    if m is None and d is not None:
        rows.append(factor(d, "Decode", f"{d.value:.0%} of H100 peak ({d.min:.0%}–{d.max:.0%})", sources))
    p = prov.prefill_utilization
    rows.append(factor(p, "Prefill", f"{p.value:.0%} of H100 peak ({p.min:.0%}–{p.max:.0%})", sources))
    s = prov.serving_overhead
    rows.append(factor(s, "Serving overhead", f"× {s.value:g} ({s.min:g}–{s.max:g}): host CPU, memory, network, idle", sources))
    pues = {pl["provider"] for pl in places}
    pu = prov.pue
    rows.append(factor(pu, "PUE", f"× {pu.value:g} ({pu.min:g}–{pu.max:g})" + ("" if len(pues) == 1 else ", varies by provider"), sources))
    cis = sorted(places, key=lambda pl: pl["grid"]["ci"]["value"])
    lo, hi = cis[0], cis[-1]
    ci_text = (f"{lo['grid']['ci']['value']:.0f} g ({lo['label']}) to {hi['grid']['ci']['value']:.0f} g ({hi['label']}) CO₂e per kWh"
               if lo is not hi else f"{lo['grid']['ci']['value']:.0f} g CO₂e per kWh ({lo['grid']['ci']['min']:.0f}–{lo['grid']['ci']['max']:.0f}), {lo['label']}")
    reg = kb.regions[lo["region"]]
    rows.append(factor(reg.carbon_intensity_gco2e_per_kwh, "Grid carbon intensity", ci_text, sources))
    w = prov.wue_l_per_kwh
    rows.append(factor(w, "Water", f"Data-centre WUE {w.value:g} L/kWh + power-plant water", sources))
    return rows


def provenance(p) -> dict:
    verified = sorted(v.at for v in p.verified)
    return {"status": p.status.value if hasattr(p.status, "value") else str(p.status),
            "generated": p.generated_at.isoformat(), "checked": verified[-1].isoformat() if verified else None,
            "stale_after": p.stale_after.isoformat() if p.stale_after else None}


def main() -> int:
    kb = ecocost.get_kb()
    pkg = pathlib.Path(ecocost.__file__).parent / "data" / "sources.yaml"
    sources = list(yaml.safe_load(pkg.read_text())["sources"].values())
    models = json.loads((SRC / "models.json").read_text(encoding="utf-8"))
    out = {"package": "ecocost", "version": version("ecocost"),
           "fetched": date.today().isoformat(), "turn": {"input": TURN["input_tokens"], "output": TURN["output_tokens"]},
           "methodology_url": "https://github.com/GooeyAI/ecocost/blob/main/METHODOLOGY.md", "models": {}}
    for name, meta in models.items():
        mid = meta.get("ecocost")
        if not mid:
            continue
        model = kb.models[mid]
        places = [place(mid, w, kb) for w in (meta.get("runs_in") or [{}])]
        r0 = ecocost.estimate(mid, provider=(meta.get("runs_in") or [{}])[0].get("provider"),
                              region=(meta.get("runs_in") or [{}])[0].get("region"), **TURN)
        out["method_version"] = r0["method_version"]
        prov = kb.providers[places[0]["provider"]]
        out["models"][name] = {
            "id": mid, "label": model.label, "creator": model.creator, "open_weights": model.open_weights,
            "total_params_b": model.total_params_b,
            "active_params_b": ({"value": model.active_params_b.value, "min": model.active_params_b.min, "max": model.active_params_b.max}
                                if model.active_params_b else None),
            "places": places, "inputs": inputs(model, prov, places, sources, kb), "provenance": provenance(model.provenance),
        }
        print(f"{name}: {mid}, {len(places)} place(s)")
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} (ecocost {out['version']}, method {out['method_version']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
