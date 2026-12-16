variable "project" {
  type = string
}

variable "env" {
  type = string
}

# =============================================================================
# DATA BLOCKS (Build JSON Policies)
# =============================================================================

# --- Trust Policies (Who can assume the roles) ---

data "aws_iam_policy_document" "lambda_assume_role" {
  statement {
    actions = ["sts:AssumeRole"]

    principals {
      type        = "Service"
      identifiers = ["lambda.amazonaws.com"]
    }
  }
}

data "aws_iam_policy_document" "sfn_assume_role" {
  statement {
    actions = ["sts:AssumeRole"]

    principals {
      type        = "Service"
      identifiers = ["states.amazonaws.com"]
    }
  }
}

# --- Permission Policies (What each role can do) ---

data "aws_iam_policy_document" "ingestion_lambda" {
  statement {
    actions = [
      "s3:GetObject",
      "s3:PutObject",
      "s3:ListBucket",
    ]
    resources = ["*"]
  }

  statement {
    actions = [
      "logs:CreateLogGroup",
      "logs:CreateLogStream",
      "logs:PutLogEvents",
    ]
    resources = ["*"]
  }

  statement {
    actions = [
      "bedrock:InvokeModel",
      "bedrock:InvokeModelWithResponseStream",
    ]
    resources = ["*"]
  }

  statement {
    actions = [
      "textract:DetectDocumentText",
      "textract:AnalyzeDocument",
      "textract:StartDocumentTextDetection",
      "textract:GetDocumentTextDetection",
    ]
    resources = ["*"]
  }
}

data "aws_iam_policy_document" "coverage_lambda" {
  statement {
    actions = [
      "s3:GetObject",
      "s3:PutObject",
      "s3:ListBucket",
    ]
    resources = ["*"]
  }

  statement {
    actions = [
      "logs:CreateLogGroup",
      "logs:CreateLogStream",
      "logs:PutLogEvents",
    ]
    resources = ["*"]
  }

  statement {
    actions = [
      "bedrock:InvokeModel",
      "bedrock:InvokeModelWithResponseStream",
    ]
    resources = ["*"]
  }
}

data "aws_iam_policy_document" "trigger_lambda" {
  statement {
    actions   = ["states:StartExecution"]
    resources = ["*"]
  }

  statement {
    actions = [
      "logs:CreateLogGroup",
      "logs:CreateLogStream",
      "logs:PutLogEvents",
    ]
    resources = ["*"]
  }
}

data "aws_iam_policy_document" "api_lambda" {
  statement {
    actions   = ["s3:PutObject"]
    resources = ["*"]
  }

  statement {
    actions = [
      "states:ListExecutions",
      "states:DescribeExecution",
    ]
    resources = ["*"]
  }

  statement {
    actions = [
      "logs:CreateLogGroup",
      "logs:CreateLogStream",
      "logs:PutLogEvents",
    ]
    resources = ["*"]
  }
}

data "aws_iam_policy_document" "step_functions" {
  statement {
    actions   = ["lambda:InvokeFunction"]
    resources = ["*"]
  }

  statement {
    actions = [
      "logs:CreateLogDelivery",
      "logs:GetLogDelivery",
      "logs:UpdateLogDelivery",
      "logs:DeleteLogDelivery",
      "logs:ListLogDeliveries",
      "logs:PutResourcePolicy",
      "logs:DescribeResourcePolicies",
      "logs:DescribeLogGroups",
    ]
    resources = ["*"]
  }
}

# =============================================================================
# RESOURCE BLOCKS (Create Roles & Attach Policies in AWS)
# =============================================================================

# --- Roles ---

resource "aws_iam_role" "ingestion_lambda" {
  name               = "${var.project}-${var.env}-ingestion-lambda-role"
  assume_role_policy = data.aws_iam_policy_document.lambda_assume_role.json
}

resource "aws_iam_role" "coverage_lambda" {
  name               = "${var.project}-${var.env}-coverage-lambda-role"
  assume_role_policy = data.aws_iam_policy_document.lambda_assume_role.json
}

resource "aws_iam_role" "payout_lambda" {
  name               = "${var.project}-${var.env}-payout-lambda-role"
  assume_role_policy = data.aws_iam_policy_document.lambda_assume_role.json
}

resource "aws_iam_role" "decision_lambda" {
  name               = "${var.project}-${var.env}-decision-lambda-role"
  assume_role_policy = data.aws_iam_policy_document.lambda_assume_role.json
}

resource "aws_iam_role" "api_lambda" {
  name               = "${var.project}-${var.env}-api-lambda-role"
  assume_role_policy = data.aws_iam_policy_document.lambda_assume_role.json
}

resource "aws_iam_role" "trigger_lambda" {
  name               = "${var.project}-${var.env}-trigger-lambda-role"
  assume_role_policy = data.aws_iam_policy_document.lambda_assume_role.json
}

resource "aws_iam_role" "step_functions" {
  name               = "${var.project}-${var.env}-step-functions-role"
  assume_role_policy = data.aws_iam_policy_document.sfn_assume_role.json
}

# --- Role Policy Attachments ---

resource "aws_iam_role_policy" "ingestion_lambda" {
  name   = "${var.project}-${var.env}-ingestion-lambda-policy"
  role   = aws_iam_role.ingestion_lambda.id
  policy = data.aws_iam_policy_document.ingestion_lambda.json
}

resource "aws_iam_role_policy" "coverage_lambda" {
  name   = "${var.project}-${var.env}-coverage-lambda-policy"
  role   = aws_iam_role.coverage_lambda.id
  policy = data.aws_iam_policy_document.coverage_lambda.json
}

resource "aws_iam_role_policy" "payout_lambda" {
  name   = "${var.project}-${var.env}-payout-lambda-policy"
  role   = aws_iam_role.payout_lambda.id
  policy = data.aws_iam_policy_document.coverage_lambda.json
}

resource "aws_iam_role_policy" "decision_lambda" {
  name   = "${var.project}-${var.env}-decision-lambda-policy"
  role   = aws_iam_role.decision_lambda.id
  policy = data.aws_iam_policy_document.coverage_lambda.json
}

resource "aws_iam_role_policy" "api_lambda" {
  name   = "${var.project}-${var.env}-api-lambda-policy"
  role   = aws_iam_role.api_lambda.id
  policy = data.aws_iam_policy_document.api_lambda.json
}

resource "aws_iam_role_policy" "trigger_lambda" {
  name   = "${var.project}-${var.env}-trigger-lambda-policy"
  role   = aws_iam_role.trigger_lambda.id
  policy = data.aws_iam_policy_document.trigger_lambda.json
}

resource "aws_iam_role_policy" "step_functions" {
  name   = "${var.project}-${var.env}-step-functions-policy"
  role   = aws_iam_role.step_functions.id
  policy = data.aws_iam_policy_document.step_functions.json
}
