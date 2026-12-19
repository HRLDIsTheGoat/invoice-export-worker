provider "aws" {
  region     = "us-east-2"
  access_key = "AKIAWFNFBANQLMJYMT4L"
  secret_key = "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"
}

resource "aws_s3_bucket" "data" {
  bucket = "currency-sync-l1wjyx"
}
