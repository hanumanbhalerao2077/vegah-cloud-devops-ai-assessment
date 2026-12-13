# AWS/Azure Infrastructure Lab

Terraform examples are teaching artifacts, not a deployed environment. **No Terraform apply/destroy is included or authorized.** AWS topology has two public subnets without public IP assignment and two private subnets; this scaffold deliberately omits NAT gateways, EC2, S3 backend, and state locking so initialization cannot create resources and costs are not implied. Production deployments require routing, egress, endpoint, subnet, ACL, IAM and operations review.

## State and environment guidance

Keep state per environment/backend with encryption, access control, versioning and locking (for AWS S3 backend, use a separately provisioned bucket and supported locking mechanism/version); never store credentials or tfstate in Git. Use separate accounts/subscriptions for stronger isolation. Example vars are in `terraform/aws/environments/dev/terraform.tfvars.example`. Validate AWS and Azure independently after Terraform is available; provider initialization requires network/provider packages.

## AWS/Azure concept mapping

| Concern | AWS | Azure |
|---|---|---|
| Private network | VPC | VNet |
| Stateful workload traffic control | Security Group on ENI/resource | NSG on subnet/NIC |
| Identity/authorization | IAM roles and policies | Entra ID + Azure RBAC; managed identity for workloads |
| Object storage | S3 bucket | Storage account / Blob container |
| Network segments | Subnets per AZ | Subnets in a VNet |

Avoid public SSH; use SSM Session Manager/Bastion or tightly scoped source CIDRs. TLS terminates at a reviewed ingress/proxy. Backups require restore tests, defined RPO/RTO, encryption and separate failure-domain copies. Monitoring should alert on availability, saturation and security events.

## Reachability troubleshooting lab

Scenario: service answers locally on the VM but remote clients time out.

1. Confirm service/listener and port locally: `sudo ss -lntp`; `curl -v http://127.0.0.1:<port>/health`.
2. Check host firewall: `sudo ufw status verbose`; `sudo nft list ruleset` (distribution-dependent).
3. Confirm bind address: a listener on `127.0.0.1` is local-only; inspect app/proxy config before changing it.
4. From a second host, test DNS and TCP: `nslookup app.example.test`, `curl -vk https://app.example.test/health`, `nc -vz <public-ip> <port>`.
5. Trace routes where supported: `traceroute -T -p <port> <public-ip>` or Windows `tracert <public-ip>`; a filtered hop is not conclusive.
6. Check cloud path: correct public/private address, route table and IGW/NAT design, SG/NSG ingress source/port, subnet ACL, load balancer target health, and outbound return route. Never open all ports as a diagnostic shortcut.
7. Check proxy/TLS/DNS separately: `openssl s_client -connect host:443 -servername host`, certificate chain/SAN/expiry, proxy logs and DNS record target.
8. Repeat a narrow connection test after one controlled change; record timestamp, source, destination, protocol and observed result.

Illustrative expected output only (not captured from a real host):

```text
$ sudo ss -lntp
LISTEN 0 128 127.0.0.1:8080 0.0.0.0:* users:(('app',pid=1234,fd=8))
$ curl -i http://127.0.0.1:8080/health
HTTP/1.1 200 OK
Content-Type: application/json
{"status":"ok"}
$ nc -vz 203.0.113.10 8080
Connection timed out
```

In that hypothetical, the listener is loopback-only, so binding/proxy configuration is one candidate cause; a timeout can also come from a route or firewall. Collect evidence to distinguish them. These values are a teaching example, not observed host output or a claim about Hanuman's PetClinic configuration.

## Validation status and free verification

Terraform v1.17.3 formatting, initialization and provider-aware `validate` passed for both AWS and Azure in this workspace. Provider plugins and `.terraform.lock.hcl` files are local; `.terraform/` directories are ignored. No `plan`, apply, cloud API call, credential or cloud resource was used. The AWS app AMI has no default and must be supplied as a verified region-specific value before any future plan.

Repeat local checks without applying anything:

```powershell
terraform -chdir=task-02-aws-azure-infrastructure/terraform/aws init -backend=false -input=false
terraform -chdir=task-02-aws-azure-infrastructure/terraform/aws validate
terraform -chdir=task-02-aws-azure-infrastructure/terraform/azure init -backend=false -input=false
terraform -chdir=task-02-aws-azure-infrastructure/terraform/azure validate
terraform fmt -check -recursive task-02-aws-azure-infrastructure/terraform
```
