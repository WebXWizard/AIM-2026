output "vpc_id" {
  value       = aws_vpc.main.id
  description = "The ID of the created VPC"
}

output "public_ip" {
  value       = aws_eip.web_eip.public_ip
  description = "The elastic public IP of the deployed EC2 server"
}

output "ec2_instance_id" {
  value       = aws_instance.web.id
  description = "The resource ID of the EC2 web server"
}
