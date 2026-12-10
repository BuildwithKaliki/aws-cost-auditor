# aws-cost-auditor

**Find AWS waste before the invoice does.** A Python CLI that audits AWS accounts (or many, via
SSO profiles) for common cost drains and outputs an actionable report with estimated savings.

```
$ cost-auditor audit --demo
aws-cost-auditor · scanning (demo) regions: us-east-1, eu-west-1
──────────────────────────────────────────────────────
  stale-ebs-snapshots   14 findings    est. $41.20/mo
  unattached-ebs         3 findings    est. $9.60/mo
  idle-rds               2 findings    est. $518.67/mo
  unattached-eips        3 findings    est. $10.80/mo
  s3-lifecycle           6 findings    est. —
  old-amis               4 findings    est. $12.40/mo
──────────────────────────────────────────────────────
  TOTAL identified: ~$592.67/mo (~$7,112.04/yr)
```

## What it checks

| Check | Waste pattern | Signal |
|---|---|---|
| **stale-ebs-snapshots** | Snapshots older than N days, not referenced by any AMI | `DescribeSnapshots` + `DescribeImages` |
| **unattached-ebs** | Volumes in `available` state with zero attachments | `DescribeVolumes` |
| **idle-rds** | DB instances <5% avg CPU over 7 days (right-size/delete candidates) | `DescribeDBInstances` + CloudWatch |
| **unattached-eips** | Elastic IPs not bound to an instance/NAT/ENI | `DescribeAddresses` |
| **s3-lifecycle** | Buckets with no lifecycle configuration (no IA/glacier transition) | `ListBuckets` + lifecycle config |
| **old-amis** | Custom AMIs (and their snapshots) older than N days | `DescribeImages` |

Every check is a small plugin in [auditors/](cost_auditor/auditors/): if it follows the protocol
in `base.py` it is discovered automatically.

## Install

```bash
pip install -e git+https://github.com/BuildwithKaliki/aws-cost-auditor.git
```

## Usage

Single account (any boto3 credential chain works — SSO, env vars, named profile):

```bash
cost-auditor audit                          # default credentials, default regions
cost-auditor audit --regions us-east-1 eu-west-1
cost-auditor audit --profile prod-sso
cost-auditor audit --report html -o report.html
cost-auditor audit --checks stale-ebs-snapshots idle-rds
```

Multi-account via SSO / named profiles:

```bash
cost-auditor audit --profiles dev-uat prod-eu prod-us
```

Demo mode — no AWS account, no credentials, runs against bundled sample data:

```bash
cost-auditor audit --demo
```

## Why this tool

Built from personal experience running FinOps clean-ups on my own AWS accounts and study setups:
after auditing the org I use for lab work I kept finding the same pattern — forgotten prod-clone RDS
instances (multi-TB each) behind stale DNS CNAMEs — so a TTL + resize-while-idle workflow recovered
most of a significant monthly run-rate. This CLI automates the *finding* half of that work.

```mermaid
flowchart LR
    A["CLI<br/>audit --profiles ..."] --> B["Session pool<br/>boto3 / SSO"]
    B --> C["Auditor plugins<br/>(auto-discovered)"]
    C --> D1["stale-ebs-snapshots"]
    C --> D2["idle-rds"]
    C --> D3["unattached-eips"]
    C --> D4["s3-lifecycle"]
    C --> D5["old-amis ..."]
    D1 --> E[Findings]
    D2 --> E
    D3 --> E
    D4 --> E
    D5 --> E
    E --> F["Renderer<br/>markdown / HTML / JSON"]
    F --> G["reports/demo-report.md"]
    F --> H["GitHub Actions artifact"]
```

## CI demo

Every push runs the CLI in demo mode on GitHub Actions and publishes the generated report as an
artifact — see the [Actions tab](../../actions). The committed sample lives at
[reports/demo-report.md](reports/demo-report.md).

## License

MIT
