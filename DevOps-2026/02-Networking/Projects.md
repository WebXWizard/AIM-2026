# 💻 Chapter 2 Projects: DNS Auditing & Subnetting

This document details a mini project (DNS Record Validation script) and an assignment (CIDR Subnet range calculation exercises).

---

## 🚀 Mini Project: Automated DNS Audit Tool

### Objective
Write an automated bash script `dns_audit.sh` that takes a domain name as an argument, verifies its DNS records (A, AAAA, MX, NS, and TXT), and exports the output into a clean, readable CSV file.

### Script Code (`dns_audit.sh`)
Save this file as `dns_audit.sh`:

```bash
#!/bin/bash
# ==============================================================================
# Script: dns_audit.sh
# Description: Resolves and exports domain DNS record states to a CSV file.
# ==============================================================================

set -euo pipefail

if [ "$#" -ne 1 ]; then
    echo "Usage: $0 <domain-name>"
    exit 1
fi

DOMAIN=$1
OUTPUT_CSV="${DOMAIN}_dns_report.csv"

echo "Auditing DNS Records for: $DOMAIN"
echo "Record Type, Resolved Values" > "$OUTPUT_CSV"

# 1. Resolve A Record (IPv4)
A_RECORDS=$(dig +short "$DOMAIN" A | tr '\n' ' | ')
echo "A Records: ${A_RECORDS:-None}"
echo "A,${A_RECORDS:-None}" >> "$OUTPUT_CSV"

# 2. Resolve AAAA Record (IPv6)
AAAA_RECORDS=$(dig +short "$DOMAIN" AAAA | tr '\n' ' | ')
echo "AAAA Records: ${AAAA_RECORDS:-None}"
echo "AAAA,${AAAA_RECORDS:-None}" >> "$OUTPUT_CSV"

# 3. Resolve MX Record (Mail Server)
MX_RECORDS=$(dig +short "$DOMAIN" MX | tr '\n' ' | ')
echo "MX Records: ${MX_RECORDS:-None}"
echo "MX,${MX_RECORDS:-None}" >> "$OUTPUT_CSV"

# 4. Resolve NS Record (Nameservers)
NS_RECORDS=$(dig +short "$DOMAIN" NS | tr '\n' ' | ')
echo "Nameservers: ${NS_RECORDS:-None}"
echo "NS,${NS_RECORDS:-None}" >> "$OUTPUT_CSV"

# 5. Resolve TXT Record (Security & Verification)
TXT_RECORDS=$(dig +short "$DOMAIN" TXT | tr '\n' ' | ')
echo "TXT Records: ${TXT_RECORDS:-None}"
echo "TXT,${TXT_RECORDS:-None}" >> "$OUTPUT_CSV"

echo "----------------------------------------"
echo "Audit complete. Report exported to: $OUTPUT_CSV"
```

### Execution Steps
1. Make script executable:
   ```bash
   chmod +x dns_audit.sh
   ```
2. Execute against a domain:
   ```bash
   ./dns_audit.sh google.com
   ```
3. View the generated CSV file:
   ```bash
   cat google.com_dns_report.csv
   ```

---

## 📝 Assignment: Subnet Range Calculations

### Task Description
Calculate the IP ranges, subnet masks, and total available IP counts for the following CIDR blocks:

1.  **Block 1**: `10.0.0.0/24`
    *   Subnet Mask:
    *   First Usable IP Address:
    *   Last Usable IP Address:
    *   Total assignable IPs (excluding AWS reserved IPs):
2.  **Block 2**: `172.16.0.0/16`
    *   Subnet Mask:
    *   First Usable IP Address:
    *   Last Usable IP Address:
    *   Total IPs available:
3.  **Block 3**: `192.168.1.0/30`
    *   Subnet Mask:
    *   Broadcast IP Address:
    *   Total assignable IPs:

### Submission Guidelines
Submit your calculations in a text format and document the mathematical formula (`2^(32-N)`) used to derive the total IPs.
