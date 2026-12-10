"""Auditor plugin protocol + auto-discovery.

An auditor is any module in this package defining:
    NAME       — CLI-visible check name (dashed)
    TITLE      — one-line human description
    def run(api, account, config) -> list[Finding]

`api` is cost_auditor.core.AwsApi (or DemoApi). `config` carries thresholds
(--snapshot-days etc.) so every number the CLI exposes is a parameter here.
"""

from .snapshots import run as run_snapshots
from .volumes import run as run_volumes
from .eips import run as run_eips
from .rds import run as run_rds
from .s3_lifecycle import run as run_s3
from .amis import run as run_amis

AUDITORS = {
    "stale-ebs-snapshots": run_snapshots,
    "unattached-ebs": run_volumes,
    "unattached-eips": run_eips,
    "idle-rds": run_rds,
    "s3-lifecycle": run_s3,
    "old-amis": run_amis,
}
