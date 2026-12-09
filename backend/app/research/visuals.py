"""Plot points and captions for matched, within-cell diagnostics."""


def insight_series(stratum):
    cells = stratum["cells"]
    effects = [
        dict(
            label=r["term"],
            value=r.get("partial_eta_squared", r.get("epsilon_squared")),
        )
        for r in stratum["factorial"].get("results", [])
    ]
    distribution = [
        dict(
            label=f"{r['language']} {r['optimization']} ×{r['concurrency']} {r['deployment']}",
            median=r["median"],
            minimum=r["minimum"],
            maximum=r["maximum"],
            q1=r["q1"],
            q3=r["q3"],
            n=r["n"],
        )
        for r in cells
    ]
    return dict(distribution=distribution, effects=effects)
