variable "environment" { type = string }
variable "vpc_id" { type = string }
variable "app_ingress_cidrs" { type = list(string) }
resource "aws_security_group" "app" {
  name_prefix = "${var.environment}-app-"
  description = "Assessment app ingress; supply approved source CIDRs"
  vpc_id      = var.vpc_id
  dynamic "ingress" {
    for_each = var.app_ingress_cidrs
    content {
      description = "HTTPS from an approved client CIDR"
      from_port   = 443
      to_port     = 443
      protocol    = "tcp"
      cidr_blocks = [ingress.value]
    }
  }
  egress {
    description = "Outbound; restrict further for production"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
  tags = {
    Environment = var.environment
  }
}
output "app_security_group_id" {
  value = aws_security_group.app.id
}
