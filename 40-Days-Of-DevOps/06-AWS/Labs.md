# 🧪 Phase 6 Labs: Cloud Networking & Security Infrastructure

Hands-on exercises to configure a secure, production-grade Virtual Private Cloud (VPC) with public and private subnets, NAT gateways, and secure host access.

---

## 🛠️ Lab 1: Designing a Secure Custom VPC using AWS CLI

### Goal
Configure a multi-tier network with public routing for web proxies and private routing for application databases.

### Step-by-Step Instructions

1. **Create the VPC**:
   Create a VPC with a Class A network block `10.0.0.0/16`:
   ```bash
   VPC_ID=$(aws ec2 create-vpc --cidr-block 10.0.0.0/16 --query "Vpc.VpcId" --output text)
   aws ec2 create-tags --resources $VPC_ID --tags Key=Name,Value=prod-vpc
   ```

2. **Create the Subnets**:
   - Create a Public Subnet (e.g. for Nginx proxy load balancers):
     ```bash
     PUB_SUBNET_ID=$(aws ec2 create-subnet --vpc-id $VPC_ID --cidr-block 10.0.1.0/24 --availability-zone us-east-1a --query "Subnet.SubnetId" --output text)
     aws ec2 create-tags --resources $PUB_SUBNET_ID --tags Key=Name,Value=public-subnet-1a
     ```
   - Create a Private Subnet (e.g. for API database engines):
     ```bash
     PRIV_SUBNET_ID=$(aws ec2 create-subnet --vpc-id $VPC_ID --cidr-block 10.0.2.0/24 --availability-zone us-east-1a --query "Subnet.SubnetId" --output text)
     aws ec2 create-tags --resources $PRIV_SUBNET_ID --tags Key=Name,Value=private-subnet-1a
     ```

3. **Configure Internet Access (IGW)**:
   - Create the Internet Gateway:
     ```bash
     IGW_ID=$(aws ec2 create-internet-gateway --query "InternetGateway.InternetGatewayId" --output text)
     aws ec2 attach-internet-gateway --vpc-id $VPC_ID --internet-gateway-id $IGW_ID
     ```
   - Create a Public Route Table pointing to the IGW:
     ```bash
     PUB_RT_ID=$(aws ec2 create-route-table --vpc-id $VPC_ID --query "RouteTable.RouteTableId" --output text)
     aws ec2 create-route --route-table-id $PUB_RT_ID --destination-cidr-block 0.0.0.0/0 --gateway-id $IGW_ID
     aws ec2 associate-route-table --subnet-id $PUB_SUBNET_ID --route-table-id $PUB_RT_ID
     ```

4. **Configure Private Internet Routing (NAT Gateway)**:
   - Allocate an Elastic IP for the NAT Gateway:
     ```bash
     ALLOC_ID=$(aws ec2 allocate-address --domain vpc --query "AllocationId" --output text)
     ```
   - Create the NAT Gateway inside the *Public Subnet*:
     ```bash
     NAT_GW_ID=$(aws ec2 create-nat-gateway --subnet-id $PUB_SUBNET_ID --allocation-id $ALLOC_ID --query "NatGateway.NatGatewayId" --output text)
     # Note: Wait a few seconds for the NAT gateway to reach the 'available' status.
     ```
   - Create a Private Route Table pointing to the NAT Gateway:
     ```bash
     PRIV_RT_ID=$(aws ec2 create-route-table --vpc-id $VPC_ID --query "RouteTable.RouteTableId" --output text)
     aws ec2 create-route --route-table-id $PRIV_RT_ID --destination-cidr-block 0.0.0.0/0 --nat-gateway-id $NAT_GW_ID
     aws ec2 associate-route-table --subnet-id $PRIV_SUBNET_ID --route-table-id $PRIV_RT_ID
     ```

5. **Verify Routing Configuration**:
   Instances in the Public Subnet will automatically map public IPs and connect to the internet. Instances in the Private Subnet will connect to the internet *only* for updates through the NAT Gateway, while being secure against public inbound traffic.

---

## 🛠️ Lab 2: Lock Down Host access via Security Groups

### Goal
Configure Security Groups (SGs) to enforce the Principle of Least Privilege.

### Step-by-Step Instructions

1. **Create Web SG**:
   ```bash
   WEB_SG_ID=$(aws ec2 create-security-group --group-name WebSecurityGroup --description "SG for public web proxies" --vpc-id $VPC_ID --query "GroupId" --output text)
   ```

2. **Add Public Traffic Access Inbound Rules**:
   Allow HTTP (80) and HTTPS (443) from anywhere (`0.0.0.0/0`):
   ```bash
   aws ec2 authorize-security-group-ingress --group-id $WEB_SG_ID --protocol tcp --port 80 --cidr 0.0.0.0/0
   aws ec2 authorize-security-group-ingress --group-id $WEB_SG_ID --protocol tcp --port 443 --cidr 0.0.0.0/0
   ```

3. **Create Database SG**:
   ```bash
   DB_SG_ID=$(aws ec2 create-security-group --group-name DatabaseSecurityGroup --description "SG for private DB engines" --vpc-id $VPC_ID --query "GroupId" --output text)
   ```

4. **Restrict Database Access to Web SG Only**:
   Instead of opening database port `5432` to the subnet, restrict it so *only* instances associated with the `WebSecurityGroup` can connect:
   ```bash
   aws ec2 authorize-security-group-ingress --group-id $DB_SG_ID --protocol tcp --port 5432 --source-group $WEB_SG_ID
   ```

---

## 📝 Assignments

### Assignment 1: S3 Bucket Policy Lockdown
- Create an S3 bucket named `company-sensitive-backups-xxxx`. Write an IAM bucket policy that denies all access to this bucket if the request does not originate from a specific VPC ID (e.g., `vpc-0123456789abcdef0`).

### Assignment 2: ALB SSL Configuration
- Define a CloudFormation or Terraform configuration block that spins up an Application Load Balancer (ALB) listening on port 443, attaches an SSL certificate from AWS Certificate Manager (ACM), and redirects port 80 traffic to port 443.
