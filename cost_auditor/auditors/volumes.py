"""Unattached EBS volumes in 'available' state."""

from ..core import Finding, est_volume_month

NAME = "unattached-ebs"
TITLE = "Volumes in 'available' state with zero attachments"


def run(api, account, config):
    findings = []
    for vol in api.call("ec2", "describe_volumes"):
        if vol.get("State") != "available":
            continue
        vid = vol.get("VolumeId", "")
        size = vol.get("Size", 0)
        last_attach = (vol.get("Attachments") or [{}])[0].get("DeleteOnTermination")
        findings.append(
            Finding(
                account=account,
                region=api.region,
                check=NAME,
                resource_id=vid,
                description=f"{vol.get('VolumeType', '?')} volume, {size} GB, unattached"
                + (" (was instance-attached)" if last_attach else ""),
                monthly_est=est_volume_month(size),
                metadata={"size_gb": size, "type": vol.get("VolumeType")},
            )
        )
    return findings
