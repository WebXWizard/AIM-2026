# ==============================================================================
# INPUT VARIABLES
# Allows customization of region, IP ranges, and instance size
# ==============================================================================

variable "aws_region" {
  description = "AWS Region to deploy resources into"
  type        = string
  default     = "us-east-1"
}

variable "project_name" {
  description = "Prefix for tagging resources"
  type        = string
  default     = "DevOps-Project-02"
}

variable "vpc_cidr" {
  description = "IP Range (CIDR block) for Virtual Private Cloud"
  type        = string
  default     = "10.0.0.0/16"
}

variable "public_subnet_cidr" {
  description = "IP Range (CIDR block) for Public Subnet"
  type        = string
  default     = "10.0.1.0/24"
}

variable "instance_type" {
  description = "AWS EC2 instance type size"
  type        = string
  default     = "t2.micro"
}
