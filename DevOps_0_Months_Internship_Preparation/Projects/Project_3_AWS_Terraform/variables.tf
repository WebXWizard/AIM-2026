variable "aws_region" {
  type        = string
  description = "The target AWS Region for resource creation"
  default     = "us-east-1"
}

variable "instance_type" {
  type        = string
  description = "Size dimensions of the virtual server"
  default     = "t2.micro"
}

variable "ami_id" {
  type        = string
  description = "Base Amazon Machine Image ID (Defaults to Ubuntu 22.04 LTS in us-east-1)"
  default     = "ami-053b0d53c279acc90" # Replace as appropriate for other regions
}

variable "key_pair_name" {
  type        = string
  description = "The name of the SSH key pair to attach to the server"
}

variable "allowed_ssh_cidr" {
  type        = string
  description = "IP CIDR permitted to connect via SSH (e.g. 203.0.113.50/32)"
  default     = "0.0.0.0/0" # WARNING: Restrict this to your public IP in practice!
}
