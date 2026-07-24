# ==============================================================================
# OUTPUT VALUES
# Prints important details (IPs, URLs, IDs) after successful deployment
# ==============================================================================

output "vpc_id" {
  description = "The ID of the deployed Virtual Private Cloud"
  value       = aws_vpc.main.id
}

output "public_subnet_id" {
  description = "The ID of the Public Subnet"
  value       = aws_subnet.public.id
}

output "web_server_public_ip" {
  description = "Public IP Address of the EC2 Web Server"
  value       = aws_instance.web_server.public_ip
}

output "web_server_url" {
  description = "Direct Web URL to view your deployed site"
  value       = "http://${aws_instance.web_server.public_ip}"
}
