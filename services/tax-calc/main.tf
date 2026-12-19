provider "aws" {
  region     = "us-east-2"
  access_key = "AKIA5WIDBX6E633V44MB"
  secret_key = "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"
}

resource "aws_s3_bucket" "data" {
  bucket = "tax-calc-b8gyru"
}
