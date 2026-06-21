# GridShield - Vault Configuration
# Development mode configuration

storage "file" {
  path = "/vault/data"
}

listener "tcp" {
  address     = "0.0.0.0:8200"
  tls_disable = 1  # Disable TLS for dev (NOT for production)
}

ui = true

# Dev mode settings
disable_mlock = true
api_addr      = "http://0.0.0.0:8200"
