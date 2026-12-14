variable "project" {
  type = string
}

variable "env" {
  type = string
}

variable "ingestion_lambda_zip_path" {
  type = string
}

variable "coverage_lambda_zip_path" {
  type = string
}

variable "ingestion_lambda_role_arn" {
  type = string
}

variable "coverage_lambda_role_arn" {
  type = string
}

variable "s3_bucket_name" {
  type = string
}

resource "aws_lambda_function" "ingestion" {
  function_name    = "${var.project}-${var.env}-ingestion"
  role             = var.ingestion_lambda_role_arn
  filename         = var.ingestion_lambda_zip_path
  source_code_hash = filebase64sha256(var.ingestion_lambda_zip_path)
  handler          = "main.handler"
  runtime          = "python3.12"

  environment {
    variables = {
      S3_BUCKET = var.s3_bucket_name
    }
  }
}

resource "aws_lambda_function" "coverage" {
  function_name    = "${var.project}-${var.env}-coverage"
  role             = var.coverage_lambda_role_arn
  filename         = var.coverage_lambda_zip_path
  source_code_hash = filebase64sha256(var.coverage_lambda_zip_path)
  handler          = "main.handler"
  runtime          = "python3.12"

  environment {
    variables = {
      S3_BUCKET = var.s3_bucket_name
    }
  }
}
