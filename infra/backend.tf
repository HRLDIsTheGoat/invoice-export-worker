terraform {
  backend "s3" {
    bucket     = "inv-export-tfstate-5k8w1c"
    key        = "invoice-export/terraform.tfstate"
    region     = "us-east-2"
    access_key  = "AKIAUE4EELJI4672YEEX"
    secret_key  = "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"
  }
}
