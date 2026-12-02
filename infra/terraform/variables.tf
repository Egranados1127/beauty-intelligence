variable "resource_group_name" {
  type        = string
  default     = "rg-beauty-intelligence-eastus2"
  description = "Nombre del Grupo de Recursos principal en Azure"
}

variable "primary_location" {
  type        = string
  default     = "eastus2"
  description = "Región primaria de Azure (East US 2)"
}

variable "dr_location" {
  type        = string
  default     = "southcentralus"
  description = "Región de recuperación ante desastres (South Central US)"
}

variable "environment" {
  type        = string
  default     = "production"
  description = "Ambiente de despliegue (production / staging)"
}

variable "postgres_admin_password" {
  type        = string
  sensitive   = true
  description = "Contraseña segura del administrador de PostgreSQL Flexible Server"
}

variable "azure_tenant_id" {
  type        = string
  description = "Tenant ID de Microsoft Entra ID para la suscripción de Azure"
  default     = "00000000-0000-0000-0000-000000000000"
}
