variable "project" {
  type = string
}

variable "env" {
  type = string
}

variable "step_functions_role_arn" {
  type = string
}

variable "definition" {
  type = string
}

resource "aws_sfn_state_machine" "this" {
  name       = "${var.project}-${var.env}-claims-workflow"
  role_arn   = var.step_functions_role_arn
  definition = var.definition
}
