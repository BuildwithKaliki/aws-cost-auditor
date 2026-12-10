"""CLI entrypoint: cost-auditor audit [--demo] [--report md|json|html]."""

import argparse
import json
import sys
from datetime import datetime, timezone

from .core import Finding
from .auditors import AUDITORS
from .report import render_markdown, render_html, render_console
from .demo import DemoApi


DEFAULT_REGIONS = ["us-east-1", "eu-west-1"]


class Config:
    def __init__(self, args):
        self.snapshot_days = args.snapshot_days
        self.ami_days = args.ami_days
        self.rds_cpu_threshold = args.rds_cpu_threshold
        self.rds_window = args.rds_window


def build_parser():
    p = argparse.ArgumentParser(
        prog="cost-auditor",
        description="Audit AWS accounts for common cost drains; output an actionable report.",
    )
    sub = p.add_subparsers(dest="command", required=True)

    audit = sub.add_parser("audit", help="run one or more checks")
    audit.add_argument("--demo", action="store_true", help="run against bundled sample data (no AWS calls)")
    audit.add_argument("--check", action="append", dest="checks", choices=sorted(AUDITORS), help="run only this check (repeatable)")
    audit.add_argument("--profile", help="boto3 named profile")
    audit.add_argument("--profiles", nargs="+", help="multiple named profiles (multi-account)")
    audit.add_argument("--regions", nargs="+", default=DEFAULT_REGIONS)
    audit.add_argument("--report", choices=["md", "json", "html"], default="md")
    audit.add_argument("-o", "--output", help="write report to file (default stdout)")
    audit.add_argument("--snapshot-days", type=int, default=90)
    audit.add_argument("--ami-days", type=int, default=180)
    audit.add_argument("--rds-cpu-threshold", type=float, default=5.0)
    audit.add_argument("--rds-window", type=int, default=7)
    return p


def get_api(args, region, profile=None):
    if args.demo:
        return DemoApi(region)

    import boto3
    import botocore.exceptions

    from .core import AwsApi

    class BotoApi(AwsApi):
        lifecycle_error = botocore.exceptions.ClientError
        timezone = timezone_

    from datetime import timezone as timezone_

    return BotoApi(boto3.Session(profile_name=profile) if profile else boto3.Session(), region)


def run_audit(args):
    config = Config(args)
    names = args.checks or sorted(AUDITORS)
    profiles = args.profiles or [args.profile]

    findings = []
    accounts = set()
    for profile in profiles:
        label = profile or "default"
        for region in args.regions:
            api = get_api(args, region, profile)
            accounts.add(label)
            for name in names:
                fn = AUDITORS[name]
                try:
                    findings.extend(fn(api, label, config))
                except Exception as exc:  # a broken check never kills the run
                    print(f"[warn] {name} failed on {label}/{region}: {exc}", file=sys.stderr)

    render_console(findings, accounts, args.regions, demo=args.demo)

    if args.report == "json":
        out = json.dumps([f.as_dict() for f in findings], indent=2)
    elif args.report == "html":
        out = render_html(findings, accounts, args.regions)
    else:
        out = render_markdown(findings, accounts, args.regions)

    if args.output:
        with open(args.output, "w") as fh:
            fh.write(out + "\n")
        print(f"\n→ report written to {args.output}")
    else:
        print()
        print(out)
    return findings


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "audit":
        run_audit(args)


if __name__ == "__main__":
    main()
