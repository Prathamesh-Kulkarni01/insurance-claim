output "ingestion_lambda_role_arn" {
  value = aws_iam_role.ingestion_lambda.arn
}

output "ingestion_lambda_role_name" {
  value = aws_iam_role.ingestion_lambda.name
}

output "coverage_lambda_role_arn" {
  value = aws_iam_role.coverage_lambda.arn
}

output "coverage_lambda_role_name" {
  value = aws_iam_role.coverage_lambda.name
}

output "payout_lambda_role_arn" {
  value = aws_iam_role.payout_lambda.arn
}

output "payout_lambda_role_name" {
  value = aws_iam_role.payout_lambda.name
}

output "decision_lambda_role_arn" {
  value = aws_iam_role.decision_lambda.arn
}

output "decision_lambda_role_name" {
  value = aws_iam_role.decision_lambda.name
}

output "api_lambda_role_arn" {
  value = aws_iam_role.api_lambda.arn
}

output "trigger_lambda_role_arn" {
  value = aws_iam_role.trigger_lambda.arn
}

output "trigger_lambda_role_name" {
  value = aws_iam_role.trigger_lambda.name
}

output "step_functions_role_arn" {
  value = aws_iam_role.step_functions.arn
}

output "step_functions_role_name" {
  value = aws_iam_role.step_functions.name
}
