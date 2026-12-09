"""Offline printable report with captions and the selected campaign's actual figures."""

import textwrap
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages


def write_pdf(root, title, counts, hypotheses, models, target, digest, figures):
    lines = [
        "Experimental objective",
        "Measure verified software workloads on this host under the recorded configuration.",
        f"Dataset target: {target}. Scheduled trials: {counts['scheduled']}. Attempted: {counts['attempted']}. Verified: {counts['verified']}.",
        f"Eligible raw-energy readings: {counts['raw']}. Eligible adjusted readings: {counts['adjusted']}.",
        "Measurement protocol",
        "The timed interval includes process and container startup, fixture reads, workload and shutdown. Builds and calibration run separately. RAPL measures hardware domains. Where valid, adjusted energy subtracts idle watts times seconds.",
        "Hypothesis evaluation",
        *[
            f"{r['id']}. {r['description']}. {r['conclusion']}. Matched blocks: {r.get('n', 'unavailable')}. Holm-adjusted p: {r.get('adjusted_p')}."
            for r in hypotheses
        ],
        "Prediction",
        *[
            f"{m['mode']}: {m['winner']}. Validation: {m['validation']}. MAE: {m['evaluation']['mae']:.4g} J."
            for m in models
        ],
        *([] if models else ["No eligible model evaluation in the selected dataset."]),
        "Validity and reproduction",
        "Background load, counter scope, runtime treatment and filesystem cache limit transfer. The accompanying archive includes the manifest, machine profile, counter calibration, full statistics and machine-readable paper tables.",
        "Dataset SHA-256: " + digest,
    ]
    wrapped = [
        line
        for paragraph in lines
        for line in [*textwrap.wrap(paragraph, width=88), ""]
    ]
    with PdfPages(
        root / "report.pdf",
        metadata={"Title": title, "Subject": "GreenBench campaign evidence"},
    ) as pdf:
        for i in range(0, len(wrapped), 40):
            fig = plt.figure(figsize=(8.27, 11.69))
            try:
                fig.text(0.08, 0.94, title, fontsize=17, wrap=True)
                fig.text(
                    0.08,
                    0.9,
                    "\n".join(wrapped[i : i + 40]),
                    va="top",
                    fontsize=10,
                    linespacing=1.4,
                )
                pdf.savefig(fig)
            finally:
                plt.close(fig)
        for f in figures:
            fig, ax = plt.subplots(figsize=(8.27, 6.5))
            try:
                ax.imshow(plt.imread(root / "figures" / (f["file"] + ".png")))
                ax.axis("off")
                fig.text(
                    0.08, 0.06, f"{f['scope']} · n={f['n']}", fontsize=9, wrap=True
                )
                pdf.savefig(fig)
            finally:
                plt.close(fig)
