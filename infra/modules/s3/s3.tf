variable "project" {
  type = string
}

variable "env" {
  type = string
}

resource "aws_s3_bucket" "this" {
  bucket = "${var.project}-${var.env}-claims-bucket"
}

resource "aws_s3_bucket_versioning" "this" {
  bucket = aws_s3_bucket.this.id

  versioning_configuration {
    status = "Enabled"
  }
}
