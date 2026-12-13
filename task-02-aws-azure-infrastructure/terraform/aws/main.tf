module "network" {
  source             = "./modules/network"
  environment        = var.environment
  vpc_cidr           = var.vpc_cidr
  availability_zones = var.availability_zones
}
module "security" {
  source            = "./modules/security"
  environment       = var.environment
  vpc_id            = module.network.vpc_id
  app_ingress_cidrs = var.app_ingress_cidrs
}
output "vpc_id" {
  value = module.network.vpc_id
}
output "private_subnet_ids" {
  value = module.network.private_subnet_ids
}
output "app_security_group_id" {
  value = module.security.app_security_group_id
}

