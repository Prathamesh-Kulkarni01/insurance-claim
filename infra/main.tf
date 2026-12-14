module "iam" {
  source = "./modules/iam"

  project = var.project
  env     = var.env
}

module "s3" {
  source = "./modules/s3"

  project = var.project
  env     = var.env
}

module "lambda" {
  source = "./modules/lambda"

  project                    = var.project
  env                        = var.env
  ingestion_lambda_zip_path  = var.ingestion_lambda_zip_path
  coverage_lambda_zip_path   = var.coverage_lambda_zip_path
  ingestion_lambda_role_arn  = module.iam.ingestion_lambda_role_arn
  coverage_lambda_role_arn   = module.iam.coverage_lambda_role_arn
  s3_bucket_name             = module.s3.bucket_name
}

module "step_functions" {
  source = "./modules/step-functions"

  project                 = var.project
  env                     = var.env
  step_functions_role_arn = module.iam.step_functions_role_arn
  definition = templatefile("${path.module}/../src/step_functions/workflow.asl.json", {
    ingestion_lambda_arn = module.lambda.ingestion_lambda_arn
    coverage_lambda_arn  = module.lambda.coverage_lambda_arn
  })
}
