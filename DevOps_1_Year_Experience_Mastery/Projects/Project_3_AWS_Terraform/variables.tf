variable "aws_region" {
  type    = string
  default = "us-east-1"
}

variable "instance_type" {
  type    = string
  default = "t2.micro"
}

variable "ami_id" {
  type    = string
  default = "ami-053b0d53c279acc90" # Ubuntu 22.04 LTS in us-east-1
}

variable "key_pair_name" {
  type        = string
  description = "Name of the AWS key pair"
}

variable "allowed_ssh_ip" {
  type        = string
  description = "IP block allowed to SSH (e.g. 203.0.113.50/32)"
  default     = "0.0.0.0/0"
}
