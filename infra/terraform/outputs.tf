output "postgres_fqdn" {
  value       = azurerm_postgresql_flexible_server.postgres.fqdn
  description = "FQDN privado de PostgreSQL Flexible Server"
}

output "aca_environment_id" {
  value       = azurerm_container_app_environment.aca_env.id
  description = "ID del ambiente de Azure Container Apps"
}

output "key_vault_uri" {
  value       = azurerm_key_vault.kv.vault_uri
  description = "URI del Key Vault para inyección de secretos vía Workload Identity"
}

output "service_bus_endpoint" {
  value       = azurerm_servicebus_namespace.sb.endpoint
  description = "Endpoint de Service Bus para CloudEvents Outbox"
}
