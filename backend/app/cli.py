"""Unattended local GreenBench commands."""

import argparse
import json
import sys
from pathlib import Path
from uuid import uuid4
from app.database.connection import SessionLocal
from app.database.migrate import migrate
from app.research import controller
from app.research.catalog import validate_ports
from app.research.design import Manifest, preview, LANGUAGES
from app.research.dataset import Selection, records
from app.research.workloads import PORTS
from app.research.statistics import analysis, hypotheses
from app.research.reporting import Report, generate, dataset_package
from app.ml.predictor import Training, train
from app.core.config import DATA_DIR
from app.core.system_info import get_system_info


def main(argv=None):
    parser = argparse.ArgumentParser(prog="greenbench")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("doctor")
    b = (
        sub.add_parser("benchmarks")
        .add_subparsers(dest="action", required=True)
        .add_parser("validate")
    )
    b.add_argument("--manifest", type=Path)
    cal = sub.add_parser("calibrate")
    cal.add_argument("--windows", type=int, default=3)
    cal.add_argument("--seconds", type=float, default=1)
    c = sub.add_parser("campaign").add_subparsers(dest="action", required=True)
    for op in [
        "preview",
        "run",
        "status",
        "resume",
        "cancel",
        "pause",
        "retry",
        "manifest",
    ]:
        p = c.add_parser(op)
        if op in ("preview", "run"):
            p.add_argument("--manifest", type=Path, required=True)
            p.add_argument("--new-id", action="store_true")
        else:
            p.add_argument("--id", required=True)
        p.add_argument("--confirm", action="store_true")
    for op in ("analyze", "train", "export", "report"):
        p = sub.add_parser(op)
        p.add_argument("--campaign", required=True)
        p.add_argument("--workload")
        p.add_argument("--size")
        p.add_argument(
            "--target",
            choices=["adjusted_energy_joules", "raw_energy_joules"],
            default="adjusted_energy_joules",
        )
        if op == "export":
            p.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    code = 0
    try:
        migrate()
        with SessionLocal() as db:
            if args.cmd == "doctor":
                out = get_system_info()
            elif args.cmd == "benchmarks":
                m = (
                    Manifest.model_validate_json(args.manifest.read_text())
                    if args.manifest
                    else Manifest(
                        languages=list(LANGUAGES),
                        workloads=list(PORTS),
                        concurrencies=[1, 2, 4, 8],
                    )
                )
                out = validate_ports(m)
                code = int(
                    any(x["status"] not in ("SUCCESS", "INAPPLICABLE") for x in out)
                )
            elif args.cmd == "calibrate":
                from app.routers.research import CalibrationPolicy

                policy = CalibrationPolicy(windows=args.windows, seconds=args.seconds)
                with controller.lock_host():
                    out = controller.calibrate(
                        db, policy.windows, policy.seconds, controller.host_profile()
                    )
                code = int(out["status"] != "SUCCESS")
            elif args.cmd == "campaign":
                if args.action in ("preview", "run"):
                    m = Manifest.model_validate_json(args.manifest.read_text())
                    if args.new_id:
                        m.campaign_id = uuid4()
                    if args.action == "preview":
                        out = preview(m)
                    else:
                        if (
                            preview(m)["nominal_trials"] > 100 or m.mode == "full"
                        ) and not args.confirm:
                            raise ValueError("Pass --confirm for long campaign")
                        cid = controller.create(db, m)
                        print(f"Campaign {cid}", file=sys.stderr, flush=True)
                        out = controller.action(db, cid, "start", args.confirm, False)
                elif args.action == "status":
                    controller.recover()
                    out = controller.summary(db, args.id)
                elif args.action == "manifest":
                    out = controller.get(db, args.id).manifest
                else:
                    out = controller.action(
                        db, args.id, args.action, args.confirm, False
                    )
                if isinstance(out, dict) and (
                    out.get("state") in ("FAILED", "INTERRUPTED", "UNAVAILABLE")
                    or out.get("counts", {}).get("FAILED", 0)
                ):
                    code = 1
            else:
                s = Selection(
                    campaign_id=args.campaign,
                    workload=args.workload,
                    size=args.size,
                    target=args.target,
                )
                if args.cmd == "analyze":
                    rows = records(db, s)
                    out = dict(
                        statistics=analysis(rows, s.target),
                        hypotheses=hypotheses(rows, s.target),
                    )
                elif args.cmd == "train":
                    out = train(db, Training(**s.model_dump()))
                    code = int(out["status"] != "TRAINED")
                elif args.cmd == "report":
                    out = generate(db, Report(**s.model_dump()))
                    out["archive"] = str(DATA_DIR / "reports" / (out["id"] + ".zip"))
                else:
                    if args.output.exists() and any(args.output.iterdir()):
                        raise ValueError("Choose a new or empty export directory")
                    _, digest = dataset_package(db, s, args.output)
                    out = dict(directory=str(args.output), sha256=digest)
        print(json.dumps(out, indent=2, default=str, allow_nan=False))
        return code
    except (ValueError, KeyError, OSError, RuntimeError) as exc:
        print(str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
