output "vpc_id" {
  value       = aws_vpc.custom_vpc.id
  description = "The ID of the custom VPC"
}

output "web_public_ip" {
  value       = aws_instance.web_node.public_ip
  description = "The public IP address of the deployed web server"
}

output "security_group_id" {
  value       = aws_security_group.web_sg.id
  description = "The ID of the Web Security Group"
}
