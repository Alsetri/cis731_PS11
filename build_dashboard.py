"""Build notebooks/ps11_dashboard.ipynb — 5 Wilke-compliant views + panel."""

from __future__ import annotations

import nbformat as nbf
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

md, code = new_markdown_cell, new_code_cell
C = []

C.append(md(r"""# Regional Tag Triage — Curator Dashboard

**Audience:** digital-archive musicology curators ingesting regional hip-hop artist metadata.
**Decision:** for each incoming artist record — auto-approve the predicted macro-region tag, or route it to a human cataloguer.

> ### So What
> **At current calibration and cohort disparity, no tag should be auto-approved — and for pre-2010 artists the system is wrong every time we have tested it, so those must be routed to review unconditionally.**

Every view reads from `out/mp10_results.json` and `out/mp9_results.json`. The corpus is
artist-level metadata and **no lyric text is loaded, computed on, or rendered anywhere in
this notebook.**"""))

C.append(code(r"""import json, pathlib
from collections import Counter
from datetime import datetime, timezone

import numpy as np
import matplotlib
import matplotlib.pyplot as plt

ROOT = pathlib.Path("..") if pathlib.Path("../out").exists() else pathlib.Path(".")
MP10 = json.loads((ROOT / "out/mp10_results.json").read_text())
MP9  = json.loads((ROOT / "out/mp9_results.json").read_text())
GOLD = [json.loads(l) for l in (ROOT / "out/gold_adjudicated.jsonl").open()]
REFRESHED = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

# Okabe-Ito: colourblind-safe (Wilke, Fundamentals of Data Visualization, Part II)
OI = {"blue": "#0072B2", "orange": "#E69F00", "green": "#009E73", "red": "#D55E00",
      "sky": "#56B4E9", "yellow": "#F0E442", "purple": "#CC79A7", "grey": "#555555"}
plt.rcParams.update({"figure.dpi": 130, "font.size": 9,
                     "axes.spines.top": False, "axes.spines.right": False})
print("last refresh:", REFRESHED)
print("graded gold objects:", MP10["data"]["gold_scored"],
      "| silver pool (advisory):", MP10["data"]["silver_pool"])"""))

# ---------------------------------------------------------------- view 1
C.append(md(r"""## View 1 · Does accuracy differ by artist generation?

**Decision rule this drives:** which records may ever be auto-approved.
Axis is **artist catalogue output by decade of first activity** — *not* listener
demographics. Reading it as audience data would be an ecological fallacy."""))

C.append(code(r"""coh = MP10["cohort_stratified"]
names = list(coh); acc = [coh[c]["accuracy"] for c in names]
lo = [coh[c]["ci95"][0] for c in names]; hi = [coh[c]["ci95"][1] for c in names]
ns = [coh[c]["n"] for c in names]
y = np.arange(len(names))

fig, ax = plt.subplots(figsize=(7.4, 3.1))
ax.hlines(y, lo, hi, color=OI["grey"], lw=2.2, alpha=.65)
cols = [OI["red"] if a == 0 else OI["blue"] for a in acc]
ax.scatter(acc, y, s=95, color=cols, zorder=3)
for i, (a, h, n) in enumerate(zip(acc, hi, ns)):
    ax.annotate(f"{a:.3f}", (a, i), xytext=(0, 11), textcoords="offset points",
                ha="center", fontsize=8.5, fontweight="bold")
    ax.annotate(f"n={n}", (h, i), xytext=(8, -3), textcoords="offset points",
                fontsize=8, color=OI["grey"])
ax.axvline(0, color="k", lw=.8)
ax.set_yticks(y); ax.set_yticklabels(names); ax.invert_yaxis()
ax.set_ylim(len(names) - 0.45, -0.95)   # headroom so the top label clears the title
ax.set_xlim(-0.04, 1.0); ax.set_xlabel("accuracy on adjudicated gold (95% CI)")
ax.set_title("Accuracy is zero on every pre-2010 cohort tested\n"
             "artist catalogue output by decade of first activity · n = 36 gold objects",
             fontsize=10, loc="left")
ax.grid(axis="x", alpha=.25)
plt.tight_layout(); plt.show()

print(f"Pre-2010 records correctly tagged: "
      f"{sum(coh[c]['accuracy']*coh[c]['n'] for c in ('1990s','2000s')):.0f}"
      f" of {sum(coh[c]['n'] for c in ('1990s','2000s'))}")"""))

C.append(md(r"""**Read:** red markers are cohorts with zero correct predictions.
The mechanism is identified, not guessed — Trap holds 494 of 1,309 silver labels
and is a 2010s–2020s style, so a system propagating silver labels is right mainly
when the artist is recent. **Route every pre-2010 record to human review.**"""))

# ---------------------------------------------------------------- view 2
C.append(md(r"""## View 2 · Can we trust the confidence score?

**Decision rule this drives:** where to set the auto-approve threshold."""))

C.append(code(r"""cal = MP10["calibration"]
fig, axes = plt.subplots(1, 2, figsize=(8.6, 3.4), sharey=True)
for ax, key, ttl in (
        (axes[0], "reliability_10bin_before", f"Raw vote share — ECE$_{{10}}$ = {cal['ece_10bin_before']:.3f}"),
        (axes[1], "reliability_10bin_after",  f"After T = {cal['temperature']:.1f} — ECE$_{{10}}$ = {cal['ece_10bin_after']:.3f}")):
    pts = [(c, a, n) for c, a, _cf, n in cal[key] if a is not None]
    ax.plot([0, 1], [0, 1], ls="--", c=OI["grey"], lw=1)
    ax.annotate("perfect calibration", (.62, .66), rotation=38, fontsize=7.5,
                color=OI["grey"])
    if pts:
        ax.plot([p[0] for p in pts], [p[1] for p in pts], c=OI["blue"], lw=1.8, zorder=2)
        ax.scatter([p[0] for p in pts], [p[1] for p in pts],
                   s=[26 + 7 * p[2] for p in pts], c=OI["blue"], zorder=3)
        for cx, a, n in pts:
            ax.annotate(f"{a:.2f}\n(n={n})", (cx, a), xytext=(0, -24),
                        textcoords="offset points", ha="center", fontsize=7.5)
    ax.axvspan(0, 0.60, color=OI["red"], alpha=.07)
    ax.set_xlim(-.02, 1.02); ax.set_ylim(-.06, 1.08)
    ax.set_xlabel("stated confidence"); ax.set_title(ttl, fontsize=9.5, loc="left")
    ax.grid(alpha=.22)
axes[0].set_ylabel("observed accuracy")
axes[0].annotate("proposed abstention zone\n(route to review)", (0.03, .92),
                 fontsize=7.5, color=OI["red"])
fig.suptitle("Stated confidence does not track accuracy until calibration · n = 36",
             fontsize=10.5, x=.01, ha="left")
plt.tight_layout(); plt.show()

print(f"ECE 10-bin {cal['ece_10bin_before']} -> {cal['ece_10bin_after']}")
print(f"ECE 15-bin {cal['ece_15bin_before']} -> {cal['ece_15bin_after']}  (identical:"
      " k=3 admits only the three confidences 1/3, 2/3, 1)")"""))

C.append(md(r"""**Read:** before calibration the model asserts 1.0 confidence on
records it gets right about 19% of the time. A temperature of 23.35 is not a tweak —
it is the model's confidence signal being flattened almost out of existence.
**With the abstention cut-off at calibrated 0.60, no record currently clears it.**"""))

# ---------------------------------------------------------------- view 3
C.append(md(r"""## View 3 · Is the system better than a trivial baseline?

**Decision rule this drives:** whether to deploy the model at all, versus a rule."""))

C.append(code(r"""comps = MP10["pre_registered_family"]["comparisons"]
lab = [f"{c['system_a']} − {c['system_b']}" for c in comps]
d = [c["delta_accuracy"] for c in comps]
lo = [c["ci95"][0] for c in comps]; hi = [c["ci95"][1] for c in comps]
q = [c["q_value_bh"] for c in comps]
y = np.arange(len(comps))

fig, ax = plt.subplots(figsize=(7.8, 3.9))
ax.axvline(0, color="k", lw=1)
ax.hlines(y, lo, hi, color=OI["grey"], lw=2, alpha=.7)
ax.scatter(d, y, s=70, color=[OI["red"] if v < 0 else OI["blue"] for v in d], zorder=3)
for i, (dv, hv, qv) in enumerate(zip(d, hi, q)):
    ax.annotate(f"{dv:+.3f}", (dv, i), xytext=(0, 10), textcoords="offset points",
                ha="center", fontsize=7.8, fontweight="bold")
    ax.annotate(f"q={qv:.3f}", (max(hi) , i), xytext=(10, -3),
                textcoords="offset points", fontsize=7.8,
                color=OI["green"] if qv <= .05 else OI["grey"])
ax.set_yticks(y); ax.set_yticklabels(lab, fontsize=8); ax.invert_yaxis()
ax.set_xlabel("difference in accuracy (95% CI, paired bootstrap B = 10,000)")
ax.set_title("Nothing survives multiple-testing correction\n"
             "8 pre-registered comparisons · Benjamini–Hochberg at α = 0.05 · 0 rejected",
             fontsize=10, loc="left")
ax.grid(axis="x", alpha=.25); ax.set_xlim(min(lo) - .10, max(hi) + .16)
plt.tight_layout(); plt.show()

for c in comps[:3]:
    print(f"{c['system_a']:>8s} − {c['system_b']:<18s} raw p={c['p_bootstrap']:.4f}"
          f"  BH q={c['q_value_bh']:.3f}  reject={c['reject_h0']}")"""))

C.append(md(r"""**Read:** the first three rows are *negative* — the retrieval system
is worse than always guessing "Trap", which scores 0.333. Two have raw p below 0.05,
but across a pre-registered family of eight the BH-adjusted q rises to 0.084 and
**no claim survives**. The defensible statement is that the model has not been shown
to beat a one-line rule."""))

# ---------------------------------------------------------------- view 4
C.append(md(r"""## View 4 · Does the ontology cover its own corpus?

**Decision rule this drives:** whether the label space is fit to catalogue against."""))

C.append(code(r"""silver = MP9["weak_supervision"]["silver_distribution"]
goldc = Counter(g["label_verbalizer"] for g in GOLD)
labels = list(silver)
s_share = np.array([silver[l] for l in labels], float); s_share /= s_share.sum()
g_share = np.array([goldc.get(l, 0) for l in labels], float); g_share /= g_share.sum()
x = np.arange(len(labels)); w = .38

fig, ax = plt.subplots(figsize=(8.2, 3.5))
ax.bar(x - w/2, s_share, w, label="silver (machine, n=1,309)", color=OI["orange"])
ax.bar(x + w/2, g_share, w, label="gold (human, n=40)", color=OI["blue"])
for xi, (a, b) in enumerate(zip(s_share, g_share)):
    if a > .03: ax.annotate(f"{a:.0%}", (xi - w/2, a), xytext=(0, 3),
                            textcoords="offset points", ha="center", fontsize=7.5)
    if b > .03: ax.annotate(f"{b:.0%}", (xi + w/2, b), xytext=(0, 3),
                            textcoords="offset points", ha="center", fontsize=7.5)
ax.set_xticks(x); ax.set_xticklabels(labels, rotation=32, ha="right", fontsize=8)
ax.set_ylabel("share of labelled records")
ax.set_title("Machine labels concentrate on Trap; human labels do not\n"
             "ontology v0.2.0 · 34% of artists carry 2+ of these labels, 18% carry none",
             fontsize=10, loc="left")
ax.legend(fontsize=8, frameon=False); ax.grid(axis="y", alpha=.25)
plt.tight_layout(); plt.show()

uncovered = [("Gangsta Rap", 350), ("Hardcore Hip Hop", 292), ("Pop Rap", 236),
             ("Hip Hop", 220), ("Conscious Hip Hop", 208), ("Abstract Hip Hop", 203),
             ("Experimental Hip Hop", 169)]
print("Most common RYM tags with NO home in ontology v0.2.0:")
for t, n in uncovered:
    print(f"  {t:24s} {n:4d} artists")"""))

C.append(md(r"""**Read:** seven of the ten commonest tags in the corpus have no label
in the ontology, so a curator cataloguing against it cannot express most of what the
collection actually contains. **Extend the label space, or scope it explicitly as a
sub-taxonomy that does not claim to partition the collection.**"""))

# ---------------------------------------------------------------- view 5
C.append(md(r"""## View 5 · How much evidence would we need to decide?

**Decision rule this drives:** how large an evaluation set to commission before trusting any of the above."""))

C.append(code(r"""pw = MP10["power_analysis"]
ns_ = [c["n"] for c in pw["empirical_curve"]]
emp = [c["half_width"] for c in pw["empirical_curve"]]
wc  = [c["half_width_p50"] for c in pw["worst_case_curve_p50"]]

fig, ax = plt.subplots(figsize=(7.2, 3.5))
ax.plot(ns_, wc, "s--", color=OI["orange"], label="worst case (p = 0.5) — the planning number")
ax.plot(ns_, emp, "o-", color=OI["blue"],
        label=f"empirical on silver pool (p = {pw['empirical_base_rate']})")
ax.axvline(50, color=OI["red"], lw=1, ls=":")
ax.annotate("n = 50\nhomework cap", (50, max(wc) * .74), fontsize=7.8,
            color=OI["red"], ha="right")
ax.axvline(385, color=OI["green"], lw=1, ls=":")
ax.annotate("n = 385 needed\nfor ±0.05", (385, max(wc) * .45), fontsize=7.8,
            color=OI["green"], ha="right")
for n_, w_ in zip(ns_, wc):
    if n_ in (50, 1000):
        ax.annotate(f"±{w_:.3f}", (n_, w_), xytext=(7, 7),
                    textcoords="offset points", fontsize=8, color=OI["orange"])
ax.set_xscale("log"); ax.set_xlabel("evaluation set size n (log scale)")
ax.set_ylabel("95% CI half-width")
ax.set_title("What our evidence can and cannot resolve\n"
             "CI width shrinks as 1/√n · current graded set is n = 36",
             fontsize=10, loc="left")
ax.legend(fontsize=8, frameon=False); ax.grid(alpha=.25)
plt.tight_layout(); plt.show()

print(f"minimum detectable difference at n=50 (worst case): "
      f"δ ≈ {pw['min_detectable_delta_at_n50_worst_case']:.3f}")
print(f"n required for ±0.05 half-width: {pw['n_required_for_pm_0_05_worst_case']}")"""))

C.append(md(r"""**Read:** at n = 50 nothing smaller than a 28-point difference is
resolvable, so the ablations in View 3 were never going to separate. Commissioning
roughly **385 annotated records** would bring the interval to ±0.05."""))

# ------------------------------------------------------- limitations panel
C.append(md(r"""## Limitations & Provenance Panel

Rendered last and deliberately in the reader's line of sight, not as a footnote."""))

C.append(code(r"""rows_src = [
    ("MusicBrainz / Wikidata", "public_domain (CC0)", "NOT TAGGED IN CODE"),
    ("RateYourMusic charts",   "ToS-restricted scrape", "NOT TAGGED IN CODE"),
    ("Genius (Tier 2 API)",    "licensed_api",        "NOT TAGGED — INV-9 conflict"),
    ("Spotify / Deezer (Tier 2)", "licensed_api",     "NOT TAGGED — INV-9 conflict"),
    ("lyrics.ovh / LRCLIB / DuckDuckGo", "unlicensed scrape", "NOT TAGGED — INV-9 conflict"),
    ("Derived vectors & DSP",  "instructor_provided", "NOT TAGGED IN CODE"),
]
biases = [
    "Ecological fallacy: cohorts are artist catalogue output, never listener demographics.",
    "Selection: corpus is 1,443 RYM-CHARTING artists; uncharted regional acts absent by construction.",
    "Slice disparity: accuracy 0.000 on both pre-2010 cohorts (View 1).",
    "Ontology coverage: 34% of artists carry 2+ labels, 18% carry none, 7 of the top 10 tags uncovered.",
    "Gold is SINGLE-ANNOTATOR with a 20% abstention rate; no inter-annotator kappa exists.",
    "Encoder is an offline hashed-n-gram STAND-IN; HuggingFace unreachable (HTTP 403).",
]
fig, ax = plt.subplots(figsize=(8.6, 5.3)); ax.axis("off")
ax.text(0, 1.0, "LIMITATIONS & PROVENANCE", fontsize=12, fontweight="bold",
        va="top", transform=ax.transAxes)
ax.text(0, .955, f"last refreshed {REFRESHED}  ·  graded n = {MP10['data']['gold_scored']} "
        f"(gold)  ·  advisory pool n = {MP10['data']['silver_pool']} (silver)",
        fontsize=8.5, color=OI["grey"], va="top", transform=ax.transAxes)

ax.text(0, .88, "Source licence classes", fontsize=9.5, fontweight="bold",
        va="top", transform=ax.transAxes)
yv = .845
for s, c, t in rows_src:
    col = OI["red"] if "INV-9" in t else OI["grey"]
    ax.text(.01, yv, s, fontsize=8, va="top", transform=ax.transAxes)
    ax.text(.40, yv, c, fontsize=8, va="top", transform=ax.transAxes, family="monospace")
    ax.text(.66, yv, t, fontsize=8, va="top", color=col, transform=ax.transAxes)
    yv -= .042

ax.text(0, yv - .02, "Uncertainty", fontsize=9.5, fontweight="bold", va="top",
        transform=ax.transAxes)
yv -= .062
for line in (f"Worst-case 95% half-width at n=50: ±{pw['worst_case_curve_p50'][1]['half_width_p50']}"
             f"   ·   minimum resolvable δ ≈ {pw['min_detectable_delta_at_n50_worst_case']:.2f}",
             f"n = {pw['n_required_for_pm_0_05_worst_case']} records required for ±0.05   ·   "
             f"0 of 8 pre-registered hypotheses survive BH at α = 0.05"):
    ax.text(.01, yv, line, fontsize=8, va="top", transform=ax.transAxes)
    yv -= .038

ax.text(0, yv - .02, "Known biases", fontsize=9.5, fontweight="bold", va="top",
        transform=ax.transAxes)
yv -= .062
for b in biases:
    ax.text(.01, yv, "• " + b, fontsize=8, va="top", transform=ax.transAxes)
    yv -= .038

ax.text(0, yv - .03, "Zero lyric text is loaded, computed on, or rendered in this "
        "dashboard. All views are artist-level.", fontsize=8.5, style="italic",
        color=OI["blue"], va="top", transform=ax.transAxes)
plt.tight_layout(); plt.show()"""))

C.append(md(r"""### Recommendation to the curator

1. **Auto-approve nothing today.** No record clears a calibrated 0.60 threshold.
2. **Route all pre-2010 artists to human review unconditionally** — measured accuracy is zero.
3. **Treat the ontology as a sub-taxonomy**, not a classification of the collection, until the seven uncovered tags are addressed.
4. **Commission ~385 annotated records** before any of the comparisons above can be read as settled."""))

nb = new_notebook(cells=C, metadata={
    "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
    "language_info": {"name": "python"}})
nbf.write(nb, "notebooks/ps11_dashboard.ipynb")
print(f"wrote notebooks/ps11_dashboard.ipynb with {len(C)} cells")
