"""Human-readable report (Markdown) and optional figures."""

from __future__ import annotations

from pathlib import Path


def _f(x, fmt="{:.3f}"):
    """Format a number; None, NaN or anything unformattable becomes a dash."""
    try:
        if x is None or x != x:
            return "–"
        return fmt.format(x)
    except (TypeError, ValueError):
        return "–"


def markdown(summ: dict, rows: list[dict]) -> str:
    fr, ix, amb, mg = summ["frames"], summ["indexing"], summ["ambiguity"], summ.get("merging", {})
    cell = summ["cell"]
    L = ["# ReIndexED run report", ""]
    L += [f"Cell a = {cell['a']}, b = {cell['b']}, c = {cell['c']} Å, β = {cell['beta']}° "
          f"(only the metric is used). Merge symmetry: {summ['merge_symmetry']}. "
          f"Lorentz-precession correction: {'on' if summ['lorentz_correction'] else 'off'}.", ""]
    L += ["## Pseudo-symmetry found from the metric", ""]
    for o in summ["pseudo_symmetry"]:
        L.append(f"- {o['operator']}: metric distortion {o['metric_distortion']:.4f}, "
                 f"spots move at most {o['max_shift_px']:.2f} px")
    L += ["", "## Frames", "",
          "| total | kept by Quality Gate | indexed | A/B decided | left out of merge |",
          "|---|---|---|---|---|",
          f"| {fr['total']} | {fr['kept_by_quality_gate']} | {fr['indexed']} | "
          f"{fr['with_ab_decision']} | {fr['excluded_from_merge']} |", ""]
    L += ["## Indexing", "",
          f"- median position rms: {_f(ix['median_rms_px'], '{:.2f}')} px",
          f"- median fraction of spots indexed: {_f(ix['median_indexed_fraction'], '{:.2f}')}",
          f"- median chance-corrected score: {_f(ix['median_chance_corrected'], '{:.2f}')}",
          f"- global detector scale: {_f(summ['calibration'].get('scale'), '{:.4f}')} "
          f"(MAD {_f(summ['calibration'].get('scale_mad'), '{:.4f}')}, "
          f"{summ['calibration'].get('n_frames', 0)} frames)", ""]
    L += ["## Ambiguity resolution", "",
          f"- frames compared: {amb.get('n_frames', 0)}, flipped to P h: {amb.get('n_flipped', 0)}",
          f"- median margin z(chosen) − z(other): {_f(amb.get('median_margin'), '{:.2f}')}",
          f"- median bootstrap stability: {_f(amb.get('median_stability'), '{:.2f}')}",
          f"- global labelling from geometry: Δχ² = {_f(amb.get('geometry_delta_chi2'), '{:.1f}')} "
          f"({'flipped' if amb.get('global_flip') else 'kept'})", ""]
    if amb.get("note"):
        L += [f"> {amb['note']}", ""]
    if mg and "cc_half" in mg:
        cc, comp = mg.get("cc_half") or {}, mg.get("completeness") or {}
        gmax = comp.get("g_max")
        pct = None if comp.get("completeness") is None else comp["completeness"] * 100
        L += ["## Merged data", "",
              f"- {mg.get('n_observations')} observations from {mg.get('frames_merged')} frames → "
              f"{mg.get('n_unique')} unique reflections, mean multiplicity "
              f"{_f(mg.get('mean_multiplicity'), '{:.2f}')}",
              f"- CC½ {_f(cc.get('cc_half'))} ± {_f(cc.get('cc_half_sd'))}, "
              f"completeness {_f(pct, '{:.1f}')} % to {_f(1 / gmax if gmax else None, '{:.2f}')} Å, "
              f"mean I/σ {_f(mg.get('mean_i_over_sigma'), '{:.1f}')}",
              f"- theta check of the reflection list: relative deficit "
              f"{_f((mg.get('theta_check') or {}).get('relative_deficit'), '{:.1e}')}",
              "", "| d (Å) | CC½ |", "|---|---|"]
        for sh in cc.get("shells", []):
            dmax = "∞" if sh.get("d_max") is None else f"{sh['d_max']:.2f}"
            L.append(f"| {dmax} – {_f(sh.get('d_min'), '{:.2f}')} | {_f(sh.get('cc_half'))} |")
        L.append("")
    elif mg.get("note"):
        L += ["## Merged data", "", f"> {mg['note']}", ""]
    flagged = [r for r in rows if r.get("flags") or r.get("excluded")]
    L += ["## Flagged frames", ""]
    if not flagged:
        L.append("None.")
    else:
        L += ["| frame | flags | excluded |", "|---|---|---|"]
        for r in flagged[:200]:
            L.append(f"| {r['frame']} | {r.get('flags', '')} | {r.get('excluded', '')} |")
    L += ["", "Flags: `zone-axis-dynamical` beam within 2° of a low-index zone (down-weighted); "
          "`unstable-AB` bootstrap agreement below 0.8; `low-margin-AB` margin below 2 (about 95 %); `small-overlap` fewer than 20 reflections shared with the reference; "
          "`rank-disagrees` Spearman prefers the other indexing; `weak-indexing` chance-corrected score below 0.3.",
          ""]
    return "\n".join(L)


def plots(s, rows, report_dir) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    report_dir = Path(report_dir)
    fig, ax = plt.subplots(1, 3, figsize=(13, 3.8))
    def finite(vals):
        return [float(v) for v in vals if v is not None and np.isfinite(v)]

    m = finite(r.get("ab_margin") for r in rows)
    if m:
        ax[0].hist(m, bins=30, color="0.2")
        ax[0].axvline(1, color="tab:red", lw=1)
    ax[0].set(title="A/B decision margin per frame", xlabel="z(chosen) − z(other)", ylabel="frames")
    if s.stats.get("cc_half"):
        sh = s.stats["cc_half"]["shells"]
        x = [0.5 * (a["g_min"] + a["g_max"]) for a in sh]
        ax[1].plot(x, [np.nan if a["cc_half"] is None else a["cc_half"] for a in sh], "o-", color="0.2")
    ax[1].set(title="CC½ by resolution", xlabel="|g| (1/Å)", ylim=(-0.1, 1.05))
    rms = finite(r.get("rms_px") for r in rows if r.get("indexed_ok"))
    if rms:
        ax[2].hist(rms, bins=30, color="0.2")
    ax[2].set(title="Indexing rms per frame", xlabel="px")
    fig.tight_layout()
    fig.savefig(report_dir / "summary.png", dpi=130)
    plt.close(fig)
