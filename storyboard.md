# PS 11 — 5-View Storyboard

**Audience.** Digital-archive musicology curators at a university library, ingesting
regional hip-hop artist metadata into a catalogue.

**Operational decision.** For each incoming artist record: **auto-approve** the
predicted macro-region tag into the catalogue, or **route it to a human cataloguer**.

**So What (one sentence).** At current calibration and cohort disparity, no tag should
be auto-approved — and for pre-2010 artists the system is wrong every time we have
tested it, so those must be routed to review unconditionally.

**Constraint observed throughout.** Zero lyric text is loaded, computed on or rendered.
All five views are artist-level and read only from `results.json`.

---

| # | Analytical question | Visual encoding | Exact source columns | Refresh cadence |
|---|---|---|---|---|
| **1** | Does accuracy differ by artist generation, and is any cohort unsafe to auto-approve? | Horizontal dot plot; 95% CI as a rule through each dot; zero line marked; `n` labelled at the interval's right edge; zero-accuracy cohorts in a distinct hue | `mp10_results.json → cohort_stratified.{1990s,2000s,2010s,2020s}.accuracy`, `.ci95`, `.n` | Per model release |
| **2** | Can a curator trust the confidence number attached to a tag? | Paired reliability curves (raw vs temperature-scaled), 45° reference, bin counts annotated, ECE in each panel title, proposed abstention zone shaded | `mp10_results.json → calibration.reliability_10bin_before`, `.reliability_10bin_after`, `.ece_10bin_before/after`, `.ece_15bin_before/after`, `.temperature` | Per model release |
| **3** | Is the model better than a trivial rule, after correcting for multiple comparisons? | Forest plot of Δ accuracy; 95% CI rules; BH q-value annotated per row; sign-coloured markers; zero line | `mp10_results.json → pre_registered_family.comparisons[].{system_a, system_b, delta_accuracy, ci95, p_bootstrap, q_value_bh, reject_h0}` | Per model release |
| **4** | Does the ontology actually cover the collection being catalogued? | Paired bars, silver vs gold share per label, direct percentage labels; uncovered-tag counts printed beneath | `mp9_results.json → weak_supervision.silver_distribution`; gold shares computed from `out/gold_adjudicated.jsonl → label_verbalizer` | Per ontology version |
| **5** | How much evidence would be needed before any of the above is settled? | CI half-width vs n on a log x-axis; worst-case (p=0.5) and empirical curves; n=50 and n=385 marked with direct labels | `mp10_results.json → power_analysis.worst_case_curve_p50[]`, `.empirical_curve[]`, `.min_detectable_delta_at_n50_worst_case`, `.n_required_for_pm_0_05_worst_case` | Per gold-set change |

---

## Wilke Part II compliance

- **Palette:** Okabe–Ito throughout, colourblind-safe; semantic colour (zero-accuracy, negative delta) is carried by hue *and* by position relative to the zero line, so it never depends on colour alone.
- **Direct labelling:** every estimate carries its numeric value beside the mark. No view requires a legend lookup to read a value; the only legends are the two-series ones in Views 4 and 5.
- **Uncertainty is never omitted:** every point estimate in Views 1, 3 and 5 is drawn with its 95% interval, and View 2 shows calibration rather than a single accuracy figure. There are no bare point estimates anywhere in the dashboard.
- **Informative titles:** each title states the finding and the units, with `n` in the subtitle rather than buried in a caption.

## Limitations & Provenance Panel

Rendered as the final view, in the reader's line of sight:
source licence classes and which are Tier 2; that `license_class` tagging is specified
but not implemented; n = 36 graded gold objects; worst-case ±0.139 half-width and
δ ≈ 0.28 minimum resolvable effect; n = 385 required for ±0.05; the six known biases;
and a UTC last-refresh timestamp computed at execution time.
