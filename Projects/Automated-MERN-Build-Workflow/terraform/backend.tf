# --- S3 Remote State Backend with DynamoDB Locking ---
# Note: You must create this S3 bucket and DynamoDB table first, or use local state by commenting this block.
terraform {
  backend "s3" {
    bucket         = "shahealam-devops-tf-state-bucket"
    key            = "mern-app/terraform.tfstate"
    region         = "us-east-1"
    dynamodb_table = "shahealam-devops-tf-state-lock"
    encrypt        = true
  }
}
