output "instance_id" {
  value       = aws_instance.web_server.id
  description = "The unique ID assigned to the EC2 server"
}

output "public_ip" {
  value       = aws_instance.web_server.public_ip
  description = "The public IP address to access the web host"
}

output "security_group_id" {
  value       = aws_security_group.web_sg.id
  description = "The ID of the security firewall rules container"
}
