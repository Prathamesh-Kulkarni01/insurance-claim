variable "env" {
  type = string
}

variable "project" {
  type = string
}

variable "region" {
  type = string
}

variable "ingestion_lambda_zip_path" {
  type = string
}

variable "coverage_lambda_zip_path" {
  type = string
}

module "insurance_claim" {
  source = "../../.."

  env                       = var.env
  project                   = var.project
  region                    = var.region
  ingestion_lambda_zip_path = var.ingestion_lambda_zip_path
  coverage_lambda_zip_path  = var.coverage_lambda_zip_path
}
