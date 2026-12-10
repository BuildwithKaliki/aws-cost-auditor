# aws-cost-auditor report

- **generated:** 2026-12-10 10:45 UTC
- **accounts:** default
- **regions:** us-east-1, eu-west-1
- **identified waste:** ~$3,707.50/mo (~$44,490.00/yr)

## idle-rds (4)

| resource | region | detail | est/mo |
|---|---|---|---|
| `arn:aws:rds::db:clone1` | us-east-1 | postgres db.m7g.8xlarge 'prod-clone-forgot-2tb' — avg CPU 0.40% over 7d (confidence: high); right-size or snapshot+delete | $1,150.00 |
| `arn:aws:rds::db:clone1` | eu-west-1 | postgres db.m7g.8xlarge 'prod-clone-forgot-2tb' — avg CPU 0.40% over 7d (confidence: high); right-size or snapshot+delete | $1,150.00 |
| `arn:aws:rds::db:clone2` | us-east-1 | mysql db.r6g.2xlarge 'uat-reporting-clone' — avg CPU 2.10% over 7d (confidence: high); right-size or snapshot+delete | $400.00 |
| `arn:aws:rds::db:clone2` | eu-west-1 | mysql db.r6g.2xlarge 'uat-reporting-clone' — avg CPU 2.10% over 7d (confidence: high); right-size or snapshot+delete | $400.00 |

## old-amis (4)

| resource | region | detail | est/mo |
|---|---|---|---|
| `ami-0fedcba9876540003` | us-east-1 | AMI 'legacy-app-2025' from 2025-10-16 (4096 GB of backing snapshots) unused tier candidate | $204.80 |
| `ami-0fedcba9876540003` | eu-west-1 | AMI 'legacy-app-2025' from 2025-10-16 (4096 GB of backing snapshots) unused tier candidate | $204.80 |
| `ami-0fedcba9876540001` | us-east-1 | AMI 'bastion-2026-03' from 2026-02-13 (100 GB of backing snapshots) unused tier candidate | $5.00 |
| `ami-0fedcba9876540001` | eu-west-1 | AMI 'bastion-2026-03' from 2026-02-13 (100 GB of backing snapshots) unused tier candidate | $5.00 |

## s3-lifecycle (12)

| resource | region | detail | est/mo |
|---|---|---|---|
| `acme-logs-2025-unsorted` | us-east-1 | no lifecycle rules — data stays full-price Standard forever; recommend: transition IA @30d, Glacier IR @90d, expire incomplete MPU @7d | — |
| `acme-data-lake-staging` | us-east-1 | no lifecycle rules — data stays full-price Standard forever; recommend: transition IA @30d, Glacier IR @90d, expire incomplete MPU @7d | — |
| `acme-backups-manual` | us-east-1 | no lifecycle rules — data stays full-price Standard forever; recommend: transition IA @30d, Glacier IR @90d, expire incomplete MPU @7d | — |
| `acme-media-uploads` | us-east-1 | no lifecycle rules — data stays full-price Standard forever; recommend: transition IA @30d, Glacier IR @90d, expire incomplete MPU @7d | — |
| `acme-terraform-state` | us-east-1 | no lifecycle rules — data stays full-price Standard forever; recommend: transition IA @30d, Glacier IR @90d, expire incomplete MPU @7d | — |
| `acme-lowered-env-dumps` | us-east-1 | no lifecycle rules — data stays full-price Standard forever; recommend: transition IA @30d, Glacier IR @90d, expire incomplete MPU @7d | — |
| `acme-logs-2025-unsorted` | eu-west-1 | no lifecycle rules — data stays full-price Standard forever; recommend: transition IA @30d, Glacier IR @90d, expire incomplete MPU @7d | — |
| `acme-data-lake-staging` | eu-west-1 | no lifecycle rules — data stays full-price Standard forever; recommend: transition IA @30d, Glacier IR @90d, expire incomplete MPU @7d | — |
| `acme-backups-manual` | eu-west-1 | no lifecycle rules — data stays full-price Standard forever; recommend: transition IA @30d, Glacier IR @90d, expire incomplete MPU @7d | — |
| `acme-media-uploads` | eu-west-1 | no lifecycle rules — data stays full-price Standard forever; recommend: transition IA @30d, Glacier IR @90d, expire incomplete MPU @7d | — |
| `acme-terraform-state` | eu-west-1 | no lifecycle rules — data stays full-price Standard forever; recommend: transition IA @30d, Glacier IR @90d, expire incomplete MPU @7d | — |
| `acme-lowered-env-dumps` | eu-west-1 | no lifecycle rules — data stays full-price Standard forever; recommend: transition IA @30d, Glacier IR @90d, expire incomplete MPU @7d | — |

## stale-ebs-snapshots (6)

| resource | region | detail | est/mo |
|---|---|---|---|
| `snap-0a1b2c3d4e5f60001` | us-east-1 | snapshot from 2026-04-14 (500 GB), no AMI reference, age 240d > 90d | $25.00 |
| `snap-0a1b2c3d4e5f60001` | eu-west-1 | snapshot from 2026-04-14 (500 GB), no AMI reference, age 240d > 90d | $25.00 |
| `snap-0a1b2c3d4e5f60002` | us-east-1 | snapshot from 2026-08-12 (200 GB), no AMI reference, age 120d > 90d | $10.00 |
| `snap-0a1b2c3d4e5f60002` | eu-west-1 | snapshot from 2026-08-12 (200 GB), no AMI reference, age 120d > 90d | $10.00 |
| `snap-0a1b2c3d4e5f60006` | us-east-1 | snapshot from 2026-07-13 (75 GB), no AMI reference, age 150d > 90d | $3.75 |
| `snap-0a1b2c3d4e5f60006` | eu-west-1 | snapshot from 2026-07-13 (75 GB), no AMI reference, age 150d > 90d | $3.75 |

## unattached-ebs (4)

| resource | region | detail | est/mo |
|---|---|---|---|
| `vol-01112223334445003` | us-east-1 | gp2 volume, 500 GB, unattached | $40.00 |
| `vol-01112223334445003` | eu-west-1 | gp2 volume, 500 GB, unattached | $40.00 |
| `vol-01112223334445001` | us-east-1 | gp3 volume, 100 GB, unattached | $8.00 |
| `vol-01112223334445001` | eu-west-1 | gp3 volume, 100 GB, unattached | $8.00 |

## unattached-eips (4)

| resource | region | detail | est/mo |
|---|---|---|---|
| `eipalloc-0aaa1111222233331` | us-east-1 | EIP 203.0.113.10 allocated but unassociated | $3.60 |
| `eipalloc-0aaa1111222233332` | us-east-1 | EIP 203.0.113.11 allocated but unassociated | $3.60 |
| `eipalloc-0aaa1111222233331` | eu-west-1 | EIP 203.0.113.10 allocated but unassociated | $3.60 |
| `eipalloc-0aaa1111222233332` | eu-west-1 | EIP 203.0.113.11 allocated but unassociated | $3.60 |

