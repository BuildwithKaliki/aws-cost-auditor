"""Idle RDS instances: avg CPUUtilization below threshold over the window.

Cheap first pass (describe + one metric per instance);CloudWatch math is
intentionally naive — this is a finding tool, not a verdict.
"""

import math
from datetime import datetime, timedelta
from ..core import Finding

NAME = "idle-rds"
TITLE = "RDS instances under --rds-cpu-threshold %% CPU over --rds-window days"

# rough monthly on-demand floors by class-generation prefix; default to conservative 100
CLASS_MONTHLY = {
    "db.t3.small": 13.7, "db.t3.medium": 27.4, "db.t3.large": 54.8,
    "db.t4g.small": 11.0, "db.t4g.medium": 22.0, "db.t4g.large": 44.0,
    "db.m5.large": 109.0, "db.m5.xlarge": 218.0, "db.m5.2xlarge": 436.0,
    "db.m7g.8xlarge": 1150.0, "db.r5.xlarge": 256.0, "db.r5.2xlarge": 512.0,
    "db.r6g.xlarge": 200.0, "db.r6g.2xlarge": 400.0,
}


def _monthly_est(instance):
    cls = (instance.get("DBInstanceClass") or "").replace("db.", "db.", 1)
    return CLASS_MONTHLY.get(cls, 100.0)


def run(api, account, config):
    findings = []
    tzinfo = getattr(api, "timezone", None)
    end = datetime.now(tzinfo) if tzinfo else datetime.utcnow()
    start = end - timedelta(days=config.rds_window)

    for db in api.call("rds", "describe_db_instances"):
        arn = db.get("DBInstanceArn", "")
        ident = db.get("DBInstanceIdentifier", "?")
        cls = db.get("DBInstanceClass", "?")
        engine = db.get("Engine", "?")

        stats = {}
        try:
            resp = api.client("cloudwatch").get_metric_statistics(
                Namespace="AWS/RDS",
                MetricName="CPUUtilization",
                Dimensions=[
                    {"Name": "DBInstanceIdentifier", "Value": ident},
                ],
                StartTime=start,
                EndTime=end,
                Period=86400,
                Statistics=["Average"],
            )
            points = [p["Average"] for p in resp.get("Datapoints", [])]
            if points:
                stats["avg_cpu_7d"] = round(sum(points) / len(points), 2)
        except Exception:
            stats["avg_cpu_7d"] = None  # no metrics yet — still report, low confidence

        avg = stats.get("avg_cpu_7d")
        if avg is not None and avg >= config.rds_cpu_threshold:
            continue

        est = _monthly_est(db)
        conf = "high" if avg is not None else "low (no CloudWatch data)"
        findings.append(
            Finding(
                account=account,
                region=api.region,
                check=NAME,
                resource_id=arn or ident,
                description=f"{engine} {cls} '{ident}' — avg CPU "
                f"{('%0.2f%%' % avg) if avg is not None else 'n/a'} over "
                f"{config.rds_window}d (confidence: {conf}); right-size or snapshot+delete",
                monthly_est=est,
                metadata={"instance_class": cls, "engine": engine, **stats},
            )
        )
    return findings
