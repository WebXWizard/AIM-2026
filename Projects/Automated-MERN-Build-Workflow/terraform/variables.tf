variable "aws_region" {
  type        = string
  description = "AWS Target Deployment Region"
  default     = "us-east-1"
}

variable "environment" {
  type        = string
  description = "Target environment tag"
  default     = "production"
}

variable "vpc_cidr" {
  type        = string
  description = "CIDR block for the custom VPC"
  default     = "10.0.0.0/16"
}

variable "public_subnet_cidr" {
  type        = string
  description = "CIDR block for public subnet"
  default     = "10.0.1.0/24"
}

variable "instance_type" {
  type        = string
  description = "EC2 Instance Size"
  default     = "t2.micro"
}

variable "ami_id" {
  type        = string
  description = "Ubuntu 22.04 LTS AMI ID"
  default     = "ami-0c7217cdde317cfec" # Canonical Ubuntu 22.04 in us-east-1
}

variable "key_name" {
  type        = string
  description = "Name of existing EC2 Key Pair for SSH access"
  default     = "my-ssh-key"
}
