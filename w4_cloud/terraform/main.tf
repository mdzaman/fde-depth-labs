# Week 4 · Cloud option (AWS) for internal and public data classes only.
# Restricted personal data and CII stay in-country under the amended PDPO: use the Helm chart on-prem
# or in a local Tier IV data centre for those workloads. Check data residency with Legal first.
terraform {
  required_version = ">= 1.7"
  required_providers { aws = { source = "hashicorp/aws", version = "~> 6.0" } }
}
provider "aws" { region = var.region }

variable "region" { type = string }          # choose with Legal; record the decision in the risk register
variable "name"   { type = string  default = "fde-ai" }

module "vpc" {
  source  = "terraform-aws-modules/vpc/aws"
  version = "~> 6.0"
  name    = var.name
  cidr    = "10.40.0.0/16"
  azs             = ["${var.region}a", "${var.region}b"]
  private_subnets = ["10.40.1.0/24", "10.40.2.0/24"]
  public_subnets  = ["10.40.101.0/24", "10.40.102.0/24"]
  enable_nat_gateway = true
}

module "eks" {
  source          = "terraform-aws-modules/eks/aws"
  version         = "~> 21.0"
  name            = var.name
  vpc_id          = module.vpc.vpc_id
  subnet_ids      = module.vpc.private_subnets
  endpoint_public_access = false
  eks_managed_node_groups = { default = { instance_types = ["m7i.large"], min_size = 2, max_size = 4, desired_size = 2 } }
}

resource "aws_ecr_repository" "api" {
  name                 = "${var.name}/api"
  image_tag_mutability = "IMMUTABLE"
  image_scanning_configuration { scan_on_push = true }
}
