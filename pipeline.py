"""Local/S3 object storage adapter and logistics cost transformation."""
import argparse, csv, io, json, hashlib
from collections import defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path
from datetime import date

ROOT=Path(__file__).parent

class LocalStore:
    def __init__(self, root): self.root=Path(root)
    def get(self,key): return (self.root/key).read_bytes()
    def put(self,key,data):
        path=self.root/key; path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(data)

class S3Store:
    def __init__(self,bucket):
        import boto3
        self.client=boto3.client("s3"); self.bucket=bucket
    def get(self,key): return self.client.get_object(Bucket=self.bucket,Key=key)["Body"].read()
    def put(self,key,data): self.client.put_object(Bucket=self.bucket,Key=key,Body=data)

def transform(raw):
    accepted, rejected, seen = [], [], set()
    for i,row in enumerate(csv.DictReader(io.StringIO(raw.decode("utf-8"))),2):
        try:
            shipment=row["shipment_id"].strip(); region=row["region"].strip()
            when=date.fromisoformat(row["ship_date"])
            cost=Decimal(row["cost_usd"])
            if not shipment or not region or not cost.is_finite() or cost<0 or cost != cost.quantize(Decimal(".01")): raise ValueError("invalid identity, region or cost")
            if row["status"] not in {"DELIVERED","IN_TRANSIT","CANCELLED"}: raise ValueError("unknown status")
            if shipment in seen: raise ValueError("duplicate shipment")
            seen.add(shipment)
            accepted.append({"shipment_id":shipment,"region":region,"month":when.strftime("%Y-%m"),"cost_cents":int(cost*100),"status":row["status"]})
        except (ValueError,KeyError,TypeError,InvalidOperation,AttributeError) as exc:
            rejected.append({"line":i,"row":row,"reason":str(exc)})
    aggregates=defaultdict(lambda:[0,0,0])
    for row in accepted:
        agg=aggregates[(row["month"],row["region"])]
        agg[0]+=1; agg[1]+=row["cost_cents"]; agg[2]+=row["status"]=="DELIVERED"
    gold=[dict(month=month,region=region,shipments=v[0],total_cost_cents=v[1],delivered=v[2])
          for (month,region),v in sorted(aggregates.items())]
    return accepted,rejected,gold

def run(store,key):
    raw=store.get(key)
    run_id=hashlib.sha256(raw).hexdigest()[:20]
    bronze=f"bronze/{run_id}/source.csv"
    store.put(bronze,raw)
    accepted,rejected,gold=transform(raw)
    outputs={}
    for layer,value in (("silver",accepted),("quarantine",rejected),("gold",gold)):
        target=f"{layer}/{run_id}/records.json"
        store.put(target,json.dumps(value,indent=2,sort_keys=True).encode()); outputs[layer]=target
    manifest=dict(run_id=run_id,source=key,bronze=bronze,outputs=outputs,
                  input_rows=len(accepted)+len(rejected),accepted=len(accepted),rejected=len(rejected))
    # Manifest is published last: readers can use this immutable run identifier.
    store.put(f"manifests/{run_id}.json",json.dumps(manifest,indent=2).encode())
    return manifest

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--root",default=str(ROOT/"lake"))
    p.add_argument("--bucket")
    p.add_argument("--key",default="landing/shipments.csv")
    args=p.parse_args()
    store=S3Store(args.bucket) if args.bucket else LocalStore(args.root)
    if not args.bucket and args.key=="landing/shipments.csv":
        store.put(args.key,(ROOT/"shipments.csv").read_bytes())
    print(json.dumps(run(store,args.key),indent=2))
