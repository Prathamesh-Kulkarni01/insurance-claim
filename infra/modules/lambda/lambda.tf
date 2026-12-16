variable "project" {
  type = string
}

variable "env" {
  type = string
}

variable "agents_zip_path" {
  type = string
}

variable "ingestion_lambda_role_arn" {
  type = string
}

variable "coverage_lambda_role_arn" {
  type = string
}

variable "payout_lambda_role_arn" {
  type = string
}

variable "decision_lambda_role_arn" {
  type = string
}

variable "api_lambda_role_arn" {
  type = string
}

variable "trigger_lambda_role_arn" {
  type = string
}

variable "s3_bucket_name" {
  type = string
}

variable "gemini_api_key" {
  type    = string
  default = ""
}

data "aws_caller_identity" "current" {}
data "aws_region" "current" {}

resource "aws_lambda_function" "ingestion" {
  function_name    = "${var.project}-${var.env}-ingestion"
  role             = var.ingestion_lambda_role_arn
  filename         = var.agents_zip_path
  source_code_hash = filebase64sha256(var.agents_zip_path)
  handler          = "ingestion.main.handler"
  runtime          = "python3.12"
  timeout          = 30

  environment {
    variables = {
      S3_BUCKET      = var.s3_bucket_name
      GEMINI_API_KEY = var.gemini_api_key
    }
  }
}

resource "aws_lambda_function" "coverage" {
  function_name    = "${var.project}-${var.env}-coverage"
  role             = var.coverage_lambda_role_arn
  filename         = var.agents_zip_path
  source_code_hash = filebase64sha256(var.agents_zip_path)
  handler          = "coverage.main.handler"
  runtime          = "python3.12"
  timeout          = 30

  environment {
    variables = {
      S3_BUCKET      = var.s3_bucket_name
      GEMINI_API_KEY = var.gemini_api_key
    }
  }
}

resource "aws_lambda_function" "payout" {
  function_name    = "${var.project}-${var.env}-payout"
  role             = var.payout_lambda_role_arn
  filename         = var.agents_zip_path
  source_code_hash = filebase64sha256(var.agents_zip_path)
  handler          = "payout.main.handler"
  runtime          = "python3.12"
  timeout          = 30

  environment {
    variables = {
      GEMINI_API_KEY = var.gemini_api_key
    }
  }
}

resource "aws_lambda_function" "decision" {
  function_name    = "${var.project}-${var.env}-decision"
  role             = var.decision_lambda_role_arn
  filename         = var.agents_zip_path
  source_code_hash = filebase64sha256(var.agents_zip_path)
  handler          = "decision.main.handler"
  runtime          = "python3.12"
}

resource "aws_lambda_function" "trigger" {
  function_name    = "${var.project}-${var.env}-trigger"
  role             = var.trigger_lambda_role_arn
  filename         = var.agents_zip_path
  source_code_hash = filebase64sha256(var.agents_zip_path)
  handler          = "trigger.main.handler"
  runtime          = "python3.12"
  timeout          = 30

  environment {
    variables = {
      STATE_MACHINE_ARN = "arn:aws:states:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:stateMachine:${var.project}-${var.env}-claims-workflow"
    }
  }
}

resource "aws_lambda_function" "api" {
  function_name    = "${var.project}-${var.env}-api"
  role             = var.api_lambda_role_arn
  filename         = var.agents_zip_path
  source_code_hash = filebase64sha256(var.agents_zip_path)
  handler          = "api.main.handler"
  runtime          = "python3.12"
  timeout          = 30

  environment {
    variables = {
      S3_BUCKET         = var.s3_bucket_name
      STATE_MACHINE_ARN = "arn:aws:states:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:stateMachine:${var.project}-${var.env}-claims-workflow"
    }
  }
}

resource "aws_lambda_function_url" "api" {
  function_name      = aws_lambda_function.api.function_name
  authorization_type = "NONE"
}
