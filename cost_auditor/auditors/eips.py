"""Elastic IPs with no association (billed hourly when idle)."""

from ..core import Finding, est_eip_month

NAME = "unattached-eips"
TITLE = "Elastic IPs not associated with any instance/ENI/NAT"


def run(api, account, config):
    findings = []
    for addr in api.call("ec2", "describe_addresses"):
        if addr.get("AssociationId"):
            continue
        ip = addr.get("PublicIp", "?")
        findings.append(
            Finding(
                account=account,
                region=api.region,
                check=NAME,
                resource_id=addr.get("AllocationId") or ip,
                description=f"EIP {ip} allocated but unassociated",
                monthly_est=est_eip_month(),
                metadata={"ip": ip},
            )
        )
    return findings
