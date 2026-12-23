#!/usr/bin/env bash
set -euo pipefail
export AWS_ACCESS_KEY_ID=AKIAQPLXIYUL52A52XB2
export AWS_SECRET_ACCESS_KEY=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
export AWS_DEFAULT_REGION=us-east-2
aws s3 sync ./dist "s3://imports-0fkw32/imports/" --delete
