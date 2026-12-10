"""DemoApi: canned AWS responses so every check runs with zero credentials.

Same interface as AwsApi (call/client), but serves fixture dicts. Region-
independent; each region gets the same fixture set (region is stamped on
findings by the audit loop, so reports still look realistic).
"""

from datetime import datetime, timedelta, timezone


def _ts(days_ago):
    return datetime.now(timezone.utc) - timedelta(days=days_ago)


FIXTURES = {
    ("ec2", "describe_snapshots"): [
        {"SnapshotId": "snap-0a1b2c3d4e5f60001", "VolumeSize": 500, "StartTime": _ts(240),
         "Description": "prod-clone full backup"},
        {"SnapshotId": "snap-0a1b2c3d4e5f60002", "VolumeSize": 200, "StartTime": _ts(120)},
        {"SnapshotId": "snap-0a1b2c3d4e5f60003", "VolumeSize": 50, "StartTime": _ts(30)},   # fresh
        {"SnapshotId": "snap-0a1b2c3d4e5f60004", "VolumeSize": 4096, "StartTime": _ts(365)},
        {"SnapshotId": "snap-0a1b2c3d4e5f60005", "VolumeSize": 100, "StartTime": _ts(200)},
        {"SnapshotId": "snap-0a1b2c3d4e5f60006", "VolumeSize": 75, "StartTime": _ts(150)},
    ],
    ("ec2", "describe_images"): [
        {"ImageId": "ami-0fedcba9876540001", "Name": "bastion-2026-03", "CreationDate": _ts(300).isoformat(),
         "BlockDeviceMappings": [{"Ebs": {"SnapshotId": "snap-0a1b2c3d4e5f60005", "VolumeSize": 100}}]},
        {"ImageId": "ami-0fedcba9876540002", "Name": "worker-2026-11", "CreationDate": _ts(20).isoformat(),
         "BlockDeviceMappings": [{"Ebs": {"SnapshotId": "snap-0new000000000001", "VolumeSize": 60}}]},
        {"ImageId": "ami-0fedcba9876540003", "Name": "legacy-app-2025", "CreationDate": _ts(420).isoformat(),
         "BlockDeviceMappings": [{"Ebs": {"SnapshotId": "snap-0a1b2c3d4e5f60004", "VolumeSize": 4096}}]},
    ],
    # NOTE: snap-...60005 and ...60004 back AMIs above, so snapshots.py must NOT flag them.
    ("ec2", "describe_volumes"): [
        {"VolumeId": "vol-01112223334445001", "Size": 100, "State": "available", "VolumeType": "gp3", "Attachments": []},
        {"VolumeId": "vol-01112223334445002", "Size": 20, "State": "in-use", "VolumeType": "gp3",
         "Attachments": [{"InstanceId": "i-0abc", "DeleteOnTermination": True}]},
        {"VolumeId": "vol-01112223334445003", "Size": 500, "State": "available", "VolumeType": "gp2", "Attachments": []},
    ],
    ("ec2", "describe_addresses"): [
        {"AllocationId": "eipalloc-0aaa1111222233331", "PublicIp": "203.0.113.10"},                  # idle
        {"AllocationId": "eipalloc-0aaa1111222233332", "PublicIp": "203.0.113.11"},                  # idle
        {"AllocationId": "eipalloc-0aaa1111222233333", "PublicIp": "203.0.113.12",
         "AssociationId": "eipassoc-0555666677778888"},                                                # in use
    ],
    ("rds", "describe_db_instances"): [
        {"DBInstanceIdentifier": "prod-clone-forgot-2tb", "DBInstanceArn": "arn:aws:rds::db:clone1",
         "DBInstanceClass": "db.m7g.8xlarge", "Engine": "postgres",
         },
        {"DBInstanceIdentifier": "uat-reporting-clone", "DBInstanceArn": "arn:aws:rds::db:clone2",
         "DBInstanceClass": "db.r6g.2xlarge", "Engine": "mysql"},
        {"DBInstanceIdentifier": "prod-primary", "DBInstanceArn": "arn:aws:rds::db:prod1",
         "DBInstanceClass": "db.r6g.xlarge", "Engine": "postgres"},
    ],
    ("s3", "list_buckets"): [
        {"Name": "acme-logs-2025-unsorted"}, {"Name": "acme-data-lake-staging"},
        {"Name": "acme-backups-manual"}, {"Name": "acme-media-uploads"},
        {"Name": "acme-terraform-state"}, {"Name": "acme-lowered-env-dumps"},
    ],
}


class DemoApi:
    """Presents FIXTURES through the same call()/client() surface AwsApi has.

    s3 lifecycle: every bucket here is *without* config, so get_bucket_lifecycle
    raises DemoLifecycleError — matching how the real API behaves.
    """

    class DemoLifecycleError(Exception):
        pass

    lifecycle_error = DemoLifecycleError
    timezone = timezone.utc

    def __init__(self, region):
        self.region = region

    def call(self, service, method, **kwargs):
        return list(FIXTURES.get((service, method), []))

    def client(self, service):
        return _DemoClient(service, self)


class _DemoClient:
    def __init__(self, service, api):
        self._service = service
        self._api = api

    def get_metric_statistics(self, **kw):
        ident = next(d["Value"] for d in kw["Dimensions"] if d["Name"] == "DBInstanceIdentifier")
        cpu = {
            "prod-clone-forgot-2tb": 0.4,
            "uat-reporting-clone": 2.1,
            "prod-primary": 41.0,   # healthy — must NOT be flagged
        }[ident]
        return {"Datapoints": [{"Average": cpu, "Timestamp": kw["StartTime"]} for _ in range(3)]}

    def get_bucket_lifecycle_configuration(self, **kw):
        raise DemoApi.DemoLifecycleError("NoSuchLifecycleConfiguration")
