# Logistics cost data lake

## Cost outliers

Open [Cost outliers](http://127.0.0.1:8768/?page=analysis) after starting the portal below.
Compare shipments within each region using the median and median absolute deviation (MAD). Groups under four are not scored. The chart summarizes the snapshot; filters narrow the table and CSV export.
Run `python3 -m unittest test_decisions test_key_audit` for regression checks.

## Investigate record quality

Run `python3 portal.py` and open [Key audit](http://127.0.0.1:8768/?page=audit).
The audit checks **shipment_id** in the shipments snapshot, not the entire upstream history.
Open **Replay lab** to compare a retry, a conflicting update and an incomplete key without changing source data.
Run `python3 -m unittest test_key_audit` to verify the rules.

```mermaid
flowchart LR
    A[shipments snapshot] --> B{Complete key?}
    B -->|No| C[Missing key]
    B -->|Yes| D{Seen before?}
    D -->|No| E[Keep reference]
    D -->|Yes| F[Compare fields]
    F --> G[Replay or conflict]
```

## Interactive analytics application

Launch the full multi-page workspace with `python3 portal.py`, then open http://127.0.0.1:8768. See [PORTAL.md](PORTAL.md) for setup, data sources, and controls.

Independent, AI-assisted portfolio project: an object-storage batch pipeline for tracking shipping costs and data quality across regions using synthetic shipments. A pluggable local/S3 backend demonstrates cloud-ready interfaces without requiring paid infrastructure.

```mermaid
flowchart LR
 A[Landing CSV] --> B[Bronze raw snapshot]
 B --> C[Validate and deduplicate]
 C --> D[Silver shipment records]
 C --> Q[Quarantine]
 D --> G[Gold monthly region metrics]
 G --> M[Run manifest]
 Q --> M
```

## Execute
Python 3.10+, no packages needed locally.
```bash
python pipeline.py
python -m unittest -v
```
The sample contains seven rows: four accepted and three rejected. The December cost measures are CA $220.00 and TX $256.50 (all accepted shipment costs, including cancelled shipments; no accounting claim). The same raw object contents produce the same run ID and outputs, with a manifest written last.

## AWS deployment option
Install `requirements-aws.txt`. Configure a properly scoped IAM identity through standard AWS authentication, create an authorized private S3 bucket, and upload the fixture to landing/shipments.csv. Then run:
```bash
python pipeline.py --bucket YOUR_BUCKET
```
The same transformation reads and writes actual S3 objects via boto3. A Glue job or EventBridge-scheduled Lambda could invoke it, using environment configuration and least-privilege permissions. Gold JSON can be registered via Glue Data Catalog for Athena, or converted to partitioned Parquet for Redshift/Spectrum analytics. The S3 adapter is provided but has not been deployed or live-tested. AWS services may incur costs.

## Trade-offs
The first occurrence of a shipment ID wins in one snapshot; conflicting corrections require a version policy. The manifest identifies completed output, not an atomic transaction across objects. No real shipment data or credentials are included. Avoid concurrent writes to identical run IDs; for production add conditional writes, encryption, retention and CI integration tests.
