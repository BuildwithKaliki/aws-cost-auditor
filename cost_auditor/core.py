"""aws-cost-auditor core: findings, session handling, audit engine."""

from dataclasses import dataclass, field


@dataclass
class Finding:
    account: str
    region: str
    check: str
    resource_id: str
    description: str
    monthly_est: float = 0.0
    metadata: dict = field(default_factory=dict)

    def as_dict(self):
        return {
            "account": self.account,
            "region": self.region,
            "check": self.check,
            "resource_id": self.resource_id,
            "description": self.description,
            "monthly_est": round(self.monthly_est, 2),
        }


# Rough on-demand price floors (USD/month) used for estimates — good enough
# to rank waste, never to bill. Regional variance is intentionally ignored.
PRICE_PER_GB_MO = {"snap-std": 0.05, "gp2-gp3": 0.08, "eip": 3.6, "nat": 32.4}


def est_snapshot_month(size_gb, region_factor=1.0):
    return float(size_gb) * PRICE_PER_GB_MO["snap-std"] * region_factor


def est_volume_month(size_gb):
    return float(size_gb) * PRICE_PER_GB_MO["gp2-gp3"]


def est_eip_month():
    return PRICE_PER_GB_MO["eip"]


class AwsApi:
    """Thin wrapper over boto3 clients.

    Demo mode swaps this for DemoApi (same methods, canned data), so every
    auditor is testable without an AWS account.
    """

    def __init__(self, session, region):
        self._session = session
        self.region = region
        self._clients = {}

    def client(self, service):
        if service not in self._clients:
            self._clients[service] = self._session.client(service, region_name=self.region)
        return self._clients[service]

    def call(self, service, method, **kwargs):
        paginator = self.client(service).get_paginator(method)
        result_key = paginator.result_keys[0].value
        out = []
        for page in paginator.paginate(**kwargs):
            out.extend(page.get(result_key, []))
        return out
