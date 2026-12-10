"""End-to-end auditor tests against DemoApi fixtures (no AWS needed)."""

import subprocess
import sys
from datetime import datetime, timezone

import pytest

from cost_auditor.auditors import AUDITORS
from cost_auditor.cli import build_parser, run_audit
from cost_auditor.demo import DemoApi


class Config:
    snapshot_days = 90
    ami_days = 180
    rds_cpu_threshold = 5.0
    rds_window = 7


@pytest.fixture(scope="module")
def findings():
    out = []
    for name, fn in AUDITORS.items():
        out.extend(fn(DemoApi("us-east-1"), "demo-acct", Config()))
    return out


def test_all_checks_ran(findings):
    assert {f.check for f in findings} == set(AUDITORS)


def test_stale_snapshots_excludes_ami_backed():
    snap_result = AUDITORS["stale-ebs-snapshots"](DemoApi("us-east-1"), "a", Config())
    ids = {f.resource_id for f in snap_result}
    # 60005 and 60004 back AMIs — must not be flagged as stale snapshots
    assert "snap-0a1b2c3d4e5f60005" not in ids
    assert "snap-0a1b2c3d4e5f60004" not in ids
    # 60003 is only 30 days old — under the 90d threshold
    assert "snap-0a1b2c3d4e5f60003" not in ids
    # 60001 (240d) and 60002 (120d) and 60006 (150d) are stale and unused
    assert ids == {"snap-0a1b2c3d4e5f60001", "snap-0a1b2c3d4e5f60002", "snap-0a1b2c3d4e5f60006"}


def test_idle_rds_flags_clones_not_prod():
    rds = AUDITORS["idle-rds"](DemoApi("us-east-1"), "a", Config())
    flagged = {f.metadata.get("instance_class") for f in rds}
    assert "db.m7g.8xlarge" in flagged and "db.r6g.2xlarge" in flagged
    assert all("prod-primary" not in f.resource_id for f in rds)
    # the m7g.8xlarge 2TB-class clone is the biggest single win
    top = max(rds, key=lambda f: f.monthly_est)
    assert top.metadata["instance_class"] == "db.m7g.8xlarge"
    assert top.metadata["avg_cpu_7d"] == 0.4


def test_unattached_eips_only_idle():
    eips = AUDITORS["unattached-eips"](DemoApi("us-east-1"), "a", Config())
    assert len(eips) == 2  # third fixture has an AssociationId


def test_unattached_volumes_available_state_only():
    vols = AUDITORS["unattached-ebs"](DemoApi("us-east-1"), "a", Config())
    assert len(vols) == 2


def test_s3_lifecycle_flags_all_demo_buckets():
    s3 = AUDITORS["s3-lifecycle"](DemoApi("us-east-1"), "a", Config())
    assert len(s3) == 6
    assert all(f.monthly_est == 0.0 for f in s3)  # deliberately no $ guess


def test_old_amis_flags_old_not_new():
    amis = AUDITORS["old-amis"](DemoApi("us-east-1"), "a", Config())
    ids = {f.resource_id for f in amis}
    assert "ami-0fedcba9876540003" in ids      # 420d
    assert "ami-0fedcba9876540001" in ids      # 300d
    assert "ami-0fedcba9876540002" not in ids  # 20d — fresh


def test_cli_json_report_end_to_end(capsys):
    args = build_parser().parse_args(["audit", "--demo", "--report", "json"])
    out = run_audit(args)
    assert out, "demo run must produce findings"


def test_cli_console_output_contains_total(capsys):
    args = build_parser().parse_args(["audit", "--demo"])
    run_audit(args)
    captured = capsys.readouterr().out
    assert "TOTAL identified" in captured
    assert "idle-rds" in captured


def test_cli_html_report(capsys, tmp_path):
    target = tmp_path / "report.html"
    args = build_parser().parse_args(
        ["audit", "--demo", "--report", "html", "-o", str(target)]
    )
    run_audit(args)
    html = target.read_text()
    assert "<!doctype html>" in html
    assert "default" in html
