variable "app_ami_id" {
  type        = string
  description = "Supply a verified Ubuntu LTS AMI ID for ap-south-1 before planning"
}
variable "instance_type" {
  type    = string
  default = "t3.micro"
}
