# Fictional application network architecture

```mermaid
flowchart TB
  Client[Approved client CIDRs] -->|HTTPS 443| Edge[Future managed ingress / TLS]
  Edge --> App[Private EC2 application subnet]
  App --> S3[(Private versioned S3 artifact bucket)]
  App --> CW[CloudWatch metrics / alarm]
  Ops[Operator via SSM or private access] --> App
  subgraph AWS Region, 2 Availability Zones
    VPC[VPC 10.20.0.0/16]
    Pub[Public subnets; no compute in scaffold]
    Priv[Private application subnets]
    VPC --> Pub
    VPC --> Priv
  end
  Edge -. routes to .-> Priv
```

This is a teaching topology. The current AWS Terraform scaffold defines VPC/subnets, a private EC2 instance, an encrypted/versioned private S3 bucket, an EC2 role with object access limited to an `assessment/` prefix plus SSM managed-instance access, and a CloudWatch CPU alarm. It omits NAT/egress and the ingress load balancer/TLS certificate, so the instance cannot be treated as a fully reachable application. Those components require cost/security review before any real plan/apply. SSH is not exposed; administrative connectivity should use SSM when network endpoints/egress and permissions are configured. The AMI ID is a placeholder and must be region-valid before planning.

Azure example similarly uses a private VNet subnet, private VM NIC, SSH public-key authentication, private HTTPS-only storage account and optional narrow Blob Data Reader RBAC assignment. There is no public IP; use private connectivity or a separately secured Bastion. Cloud resources can incur charges if applied.
