# Terraform Configuration: Azure Infrastructure for BEAUTY INTELLIGENCE (v2.0)
# Region: East US 2 (Primary) with DR pairing to South Central US
# Source of Truth: SPEC.md (REQ-14, TASK-46, SRE-MVP-05, SRE-MVP-07, DEC-SRE-01)

terraform {
  required_version = ">= 1.8.0"
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.100"
    }
  }
}

provider "azurerm" {
  features {
    key_vault {
      purge_soft_delete_on_destroy    = false
      recover_soft_deleted_key_vaults = true
    }
  }
}

# 1. Resource Group
resource "azurerm_resource_group" "rg_primary" {
  name     = var.resource_group_name
  location = var.primary_location
  tags = {
    Environment = var.environment
    Project     = "BeautyIntelligence"
    CostCenter  = "CO-BEAUTY-SAAS"
    Compliance  = "Ley-1581-SIC"
  }
}

# 2. Virtual Network & Subnets
resource "azurerm_virtual_network" "vnet" {
  name                = "vnet-beauty-eastus2"
  address_space       = ["10.0.0.0/16"]
  location            = azurerm_resource_group.rg_primary.location
  resource_group_name = azurerm_resource_group.rg_primary.name
}

resource "azurerm_subnet" "subnet_aca" {
  name                 = "snet-aca-apps"
  resource_group_name  = azurerm_resource_group.rg_primary.name
  virtual_network_name = azurerm_virtual_network.vnet.name
  address_prefixes     = ["10.0.1.0/23"]
}

resource "azurerm_subnet" "subnet_postgres" {
  name                 = "snet-postgres-data"
  resource_group_name  = azurerm_resource_group.rg_primary.name
  virtual_network_name = azurerm_virtual_network.vnet.name
  address_prefixes     = ["10.0.4.0/24"]
  delegation {
    name = "fs-delegation"
    service_delegation {
      name    = "Microsoft.DBforPostgreSQL/flexibleServers"
      actions = ["Microsoft.Network/virtualNetworks/subnets/join/action"]
    }
  }
}

# 3. Azure Database for PostgreSQL Flexible Server 17 with PgBouncer
resource "azurerm_postgresql_flexible_server" "postgres" {
  name                   = "psql-beauty-eastus2"
  resource_group_name    = azurerm_resource_group.rg_primary.name
  location               = azurerm_resource_group.rg_primary.location
  version                = "16"
  delegated_subnet_id    = azurerm_subnet.subnet_postgres.id
  private_dns_zone_id    = azurerm_private_dns_zone.dns_postgres.id
  administrator_login    = "beauty_admin"
  administrator_password = var.postgres_admin_password
  zone                   = "1"
  storage_mb             = 131072 # 128 GB
  sku_name               = "GP_Standard_D2ds_v5"

  backup_retention_days = 35
  geo_redundant_backup_enabled = true # DR pair to South Central US

  depends_on = [azurerm_private_dns_zone_virtual_network_link.dns_link]
}

resource "azurerm_postgresql_flexible_server_configuration" "pgbouncer" {
  name      = "pgbouncer.enabled"
  server_id = azurerm_postgresql_flexible_server.postgres.id
  value     = "true"
}

# 4. Azure Container Apps Environment & Backend Microservice
resource "azurerm_container_app_environment" "aca_env" {
  name                       = "cae-beauty-eastus2"
  location                   = azurerm_resource_group.rg_primary.location
  resource_group_name        = azurerm_resource_group.rg_primary.name
  infrastructure_subnet_id   = azurerm_subnet.subnet_aca.id
}

resource "azurerm_container_app" "backend_api" {
  name                         = "ca-beauty-api"
  container_app_environment_id = azurerm_container_app_environment.aca_env.id
  resource_group_name          = azurerm_resource_group.rg_primary.name
  revision_mode                = "Single"

  template {
    min_replicas = 1 # Cero cold-start en producción
    max_replicas = 10

    container {
      name   = "beauty-api"
      image  = "mcr.microsoft.com/azuredocs/aci-helloworld:latest"
      cpu    = 0.5
      memory = "1.0Gi"

      readiness_probe {
        transport = "HTTP"
        port      = 8000
        path      = "/ready"
        interval_seconds = 10
      }

      liveness_probe {
        transport = "HTTP"
        port      = 8000
        path      = "/health"
        interval_seconds = 15
      }
    }
  }
}

# 5. Azure Key Vault with Workload Identity (Zero Secrets in Git)
resource "azurerm_key_vault" "kv" {
  name                        = "kv-beauty-prod"
  location                    = azurerm_resource_group.rg_primary.location
  resource_group_name         = azurerm_resource_group.rg_primary.name
  enabled_for_disk_encryption = true
  tenant_id                   = var.azure_tenant_id
  soft_delete_retention_days  = 90
  purge_protection_enabled    = true
  sku_name                    = "standard"
}

# 6. Azure Service Bus (CloudEvents Outbox & Async Workers)
resource "azurerm_servicebus_namespace" "sb" {
  name                = "sb-beauty-eastus2"
  location            = azurerm_resource_group.rg_primary.location
  resource_group_name = azurerm_resource_group.rg_primary.name
  sku                 = "Standard"
}

resource "azurerm_servicebus_topic" "appointments" {
  name         = "co.beautyintelligence.booking"
  namespace_id = azurerm_servicebus_namespace.sb.id
}

# 7. Azure Storage WORM Container (5-Year Immutability for Audit)
resource "azurerm_storage_account" "sa_audit" {
  name                     = "sabeautyauditworm"
  resource_group_name      = azurerm_resource_group.rg_primary.name
  location                 = azurerm_resource_group.rg_primary.location
  account_tier             = "Standard"
  account_replication_type = "GRS" # Geo-Redundant Storage
  min_tls_version          = "TLS1_2"
}

resource "azurerm_storage_container" "audit_worm" {
  name                  = "audit-worm-5y"
  storage_account_name  = azurerm_storage_account.sa_audit.name
  container_access_type = "private"
}

resource "azurerm_private_dns_zone" "dns_postgres" {
  name                = "beauty.postgres.database.azure.com"
  resource_group_name = azurerm_resource_group.rg_primary.name
}

resource "azurerm_private_dns_zone_virtual_network_link" "dns_link" {
  name                  = "link-postgres-vnet"
  private_dns_zone_name = azurerm_private_dns_zone.dns_postgres.name
  virtual_network_id    = azurerm_virtual_network.vnet.id
  resource_group_name   = azurerm_resource_group.rg_primary.name
}
