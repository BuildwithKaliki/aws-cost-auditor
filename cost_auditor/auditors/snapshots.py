"""Stale EBS snapshots: older than N days AND not backing any AMI."""

from datetime import datetime, timezone, timedelta
from ..core import Finding, est_snapshot_month

NAME = "stale-ebs-snapshots"
TITLE = "Snapshots older than --snapshot-days not referenced by any AMI"


def run(api, account, config):
    cutoff = datetime.now(timezone.utc) - timedelta(days=config.snapshot_days)
    snapshots = api.call("ec2", "describe_snapshots", OwnerIds=["self"])
    if not snapshots:
        return []

    used_by_amis = set()
    for image in api.call("ec2", "describe_images", Owners=["self"]):
        for bdm in image.get("BlockDeviceMappings", []):
            snap = bdm.get("Ebs", {}).get("SnapshotId")
            if snap:
                used_by_amis.add(snap)

    findings = []
    for snap in snapshots:
        started = snap.get("StartTime")
        snap_id = snap.get("SnapshotId", "")
        if not started:
            continue
        if started.tzinfo is None:
            started = started.replace(tzinfo=timezone.utc)
        if snap_id in used_by_amis:
            continue
        if started >= cutoff:
            continue
        size = snap.get("VolumeSize", 0)
        findings.append(
            Finding(
                account=account,
                region=api.region,
                check=NAME,
                resource_id=snap_id,
                description=f"snapshot from {started.date()} ({size} GB), no AMI reference, "
                f"age {int((datetime.now(timezone.utc) - started).days)}d > {config.snapshot_days}d",
                monthly_est=est_snapshot_month(size),
                metadata={"size_gb": size, "started": started.date().isoformat()},
            )
        )
    return findings
