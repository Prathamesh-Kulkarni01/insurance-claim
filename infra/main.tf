module "iam" {
  source = "./modules/iam"

  project = var.project
  env     = var.env
}

module "lambda" {
  source = "./modules/lambda"

  project                   = var.project
  env                       = var.env
  agents_zip_path           = var.agents_zip_path
  gemini_api_key            = var.gemini_api_key
  ingestion_lambda_role_arn = module.iam.ingestion_lambda_role_arn
  coverage_lambda_role_arn  = module.iam.coverage_lambda_role_arn
  payout_lambda_role_arn    = module.iam.payout_lambda_role_arn
  decision_lambda_role_arn  = module.iam.decision_lambda_role_arn
  api_lambda_role_arn       = module.iam.api_lambda_role_arn
  trigger_lambda_role_arn   = module.iam.trigger_lambda_role_arn
  s3_bucket_name            = "${var.project}-${var.env}-claims-bucket"
}

module "s3" {
  source = "./modules/s3"

  project             = var.project
  env                 = var.env
  trigger_lambda_arn  = module.lambda.trigger_lambda_arn
  trigger_lambda_name = module.lambda.trigger_lambda_name
}

module "step_functions" {
  source = "./modules/step-functions"

  project                 = var.project
  env                     = var.env
  step_functions_role_arn = module.iam.step_functions_role_arn
  definition = templatefile("${path.module}/../src/step_functions/workflow.asl.json", {
    ingestion_lambda_arn = module.lambda.ingestion_lambda_arn
    coverage_lambda_arn  = module.lambda.coverage_lambda_arn
    payout_lambda_arn    = module.lambda.payout_lambda_arn
    decision_lambda_arn  = module.lambda.decision_lambda_arn
  })
}
