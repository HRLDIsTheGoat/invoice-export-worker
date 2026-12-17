#!/usr/bin/env bash
# copy last month's invoices to the archive bucket
set -euo pipefail

export AWS_ACCESS_KEY_ID="AKIA4XDIJUNRAVKSEUTQ"
export AWS_SECRET_ACCESS_KEY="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"
export AWS_DEFAULT_REGION="us-east-2"

month="$(date -d 'last month' +%Y/%m)"
aws s3 sync "/srv/invoices/$month" "s3://inv-export-archive-7f3k2q/invoices/$month"
