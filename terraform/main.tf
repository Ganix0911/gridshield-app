# GridShield - Terraform Main Configuration

terraform {
  required_version = ">= 1.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }

  # Remote state storage (optional - uncomment for team use)
  # backend "s3" {
  #   bucket = "gridshield-terraform-state"
  #   key    = "terraform.tfstate"
  #   region = "ap-south-1"
  # }
}

provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      Project     = "GridShield"
      Environment = "dev"
      ManagedBy   = "Terraform"
    }
  }
}
