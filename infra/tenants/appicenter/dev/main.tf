variable "env" {
  type = string
}

variable "project" {
  type = string
}

variable "region" {
  type = string
}

variable "agents_zip_path" {
  type = string
}

variable "gemini_api_key" {
  type    = string
  default = ""
}

module "insurance_claim" {
  source = "../../.."

  env             = var.env
  project         = var.project
  region          = var.region
  agents_zip_path = var.agents_zip_path
  gemini_api_key  = var.gemini_api_key
}
