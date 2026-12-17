"""Archive generated invoices to S3."""
import argparse
import logging
import os
from datetime import date
from pathlib import Path

import boto3
import requests
from dotenv import load_dotenv

load_dotenv()
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("invoice-export")


def find_invoices(export_dir):
    return sorted(Path(export_dir).glob("*.pdf"))


def object_key(path, day):
    return f"invoices/{day:%Y/%m}/{path.name}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="list files without uploading")
    args = parser.parse_args()

    bucket = os.environ["S3_BUCKET"]
    invoices = find_invoices(os.getenv("EXPORT_DIR", "./exports"))
    log.info("%d invoice(s) to upload", len(invoices))

    # credentials are read from AWS_ACCESS_KEY_ID / AWS_SECRET_ACCESS_KEY
    s3 = None if args.dry_run else boto3.client("s3")
    for path in invoices:
        key = object_key(path, date.today())
        if s3:
            s3.upload_file(str(path), bucket, key)
        log.info("%s -> s3://%s/%s", path.name, bucket, key)

    webhook = os.getenv("STATUS_WEBHOOK_URL")
    if webhook and not args.dry_run:
        requests.get(webhook, timeout=10)


if __name__ == "__main__":
    main()
