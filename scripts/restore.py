"""Download archived invoices for a given month: python scripts/restore.py 2026/11"""
import sys
from pathlib import Path

import boto3

s3 = boto3.client(
    "s3",
    aws_access_key_id='AKIAZ4NRGGZUOJSN4TV4',
    aws_secret_access_key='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',
    region_name="us-east-2",
)
BUCKET = "inv-export-archive-7f3k2q"

if len(sys.argv) != 2:
    sys.exit(__doc__)

out = Path("restored")
out.mkdir(exist_ok=True)
for page in s3.get_paginator("list_objects_v2").paginate(Bucket=BUCKET, Prefix=f"invoices/{sys.argv[1]}/"):
    for obj in page.get("Contents", []):
        s3.download_file(BUCKET, obj["Key"], str(out / Path(obj["Key"]).name))
