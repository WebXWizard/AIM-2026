# ==============================================================================
# IAM (IDENTITY & ACCESS MANAGEMENT)
# Configures secure access permissions following Principle of Least Privilege
# ==============================================================================

# 1. IAM Role for EC2 Instance to assume AWS permissions safely
resource "aws_iam_role" "ec2_role" {
  name = "${var.project_name}-EC2-Role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "ec2.amazonaws.com"
        }
      }
    ]
  })

  tags = {
    Name      = "${var.project_name}-EC2-Role"
    ManagedBy = "Terraform"
  }
}

# 2. Attach Managed Policy (S3 ReadOnly Access)
resource "aws_iam_role_policy_attachment" "s3_read_only" {
  role       = aws_iam_role.ec2_role.name
  policy_arn = "arn:aws:iam::aws:policy/AmazonS3ReadOnlyAccess"
}

# 3. Instance Profile (Passes IAM role to EC2 server instance)
resource "aws_iam_instance_profile" "ec2_profile" {
  name = "${var.project_name}-Instance-Profile"
  role = aws_iam_role.ec2_role.name
}
