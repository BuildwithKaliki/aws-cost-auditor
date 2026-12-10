"""Buckets with no lifecycle configuration — no IA/glacier transitions on deck."""

from ..core import Finding

NAME = "s3-lifecycle"
TITLE = "Buckets without a lifecycle configuration (no IA/glacier transition)"


def run(api, account, config):
    findings = []
    for bucket in api.call("s3", "list_buckets"):
        name = bucket.get("Name", "")
        if not name:
            continue
        has_lifecycle = False
        try:
            api.client("s3").get_bucket_lifecycle_configuration(Bucket=name)
            has_lifecycle = True
        except api.lifecycle_error:
            has_lifecycle = False
        if has_lifecycle:
            continue
        findings.append(
            Finding(
                account=account,
                region=api.region,
                check=NAME,
                resource_id=name,
                description="no lifecycle rules — data stays full-price Standard forever; "
                "recommend: transition IA @30d, Glacier IR @90d, expire incomplete MPU @7d",
                monthly_est=0.0,  # savings depend on data profile; report, don't guess
                metadata={"bucket": name},
            )
        )
    return findings
