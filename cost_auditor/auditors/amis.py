"""Old custom AMIs and the snapshots backing them."""

from datetime import datetime, timezone, timedelta
from ..core import Finding, est_snapshot_month

NAME = "old-amis"
TITLE = "Self-owned AMIs older than --ami-days and their backing snapshots"


def run(api, account, config):
    cutoff = datetime.now(timezone.utc) - timedelta(days=config.ami_days)
    images = api.call("ec2", "describe_images", Owners=["self"])
    findings = []
    for image in images:
        created_raw = image.get("CreationDate")
        if not created_raw:
            continue
        created = datetime.fromisoformat(created_raw.replace("Z", "+00:00"))
        if created >= cutoff:
            continue
        # sum backing snapshot sizes
        total_gb = 0
        snap_ids = []
        for bdm in image.get("BlockDeviceMappings", []):
            ebs = bdm.get("Ebs", {})
            total_gb += ebs.get("VolumeSize", 0) or 0
            snap_ids.append(ebs.get("SnapshotId", ""))
        findings.append(
            Finding(
                account=account,
                region=api.region,
                check=NAME,
                resource_id=image.get("ImageId", ""),
                description=f"AMI '{image.get('Name', '?')}' from {created.date()} "
                f"({total_gb} GB of backing snapshots) unused tier candidate",
                monthly_est=est_snapshot_month(total_gb),
                metadata={"created": created.date().isoformat(), "snapshots": snap_ids},
            )
        )
    return findings
