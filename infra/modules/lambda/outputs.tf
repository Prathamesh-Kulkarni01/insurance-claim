output "ingestion_lambda_arn" {
  value = aws_lambda_function.ingestion.arn
}

output "ingestion_lambda_name" {
  value = aws_lambda_function.ingestion.function_name
}

output "coverage_lambda_arn" {
  value = aws_lambda_function.coverage.arn
}

output "coverage_lambda_name" {
  value = aws_lambda_function.coverage.function_name
}

output "payout_lambda_arn" {
  value = aws_lambda_function.payout.arn
}

output "payout_lambda_name" {
  value = aws_lambda_function.payout.function_name
}

output "decision_lambda_arn" {
  value = aws_lambda_function.decision.arn
}

output "decision_lambda_name" {
  value = aws_lambda_function.decision.function_name
}

output "trigger_lambda_arn" {
  value = aws_lambda_function.trigger.arn
}

output "trigger_lambda_name" {
  value = aws_lambda_function.trigger.function_name
}

output "api_function_url" {
  value = aws_lambda_function_url.api.function_url
}
