# --- S3 Remote State Backend with DynamoDB Locking ---
# Note: In a production environment, you must create this S3 bucket and DynamoDB table first.
# To test locally without S3/DynamoDB, comment out this block.
terraform {
  backend "s3" {
    bucket         = "shahealam-devops-tf-state-bucket"
    key            = "network-infrastructure/terraform.tfstate"
    region         = "us-east-1"
    dynamodb_table = "shahealam-devops-tf-state-lock"
    encrypt        = true
  }
}
