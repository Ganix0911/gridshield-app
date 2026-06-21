# GridShield - Vault Read-Only Policy
# Allows the application to read secrets but not modify them

# Allow reading database credentials
path "secret/data/gridshield/db" {
  capabilities = ["read"]
}

# Allow reading application secrets
path "secret/data/gridshield/app" {
  capabilities = ["read"]
}

# Deny everything else by default (Vault's default behavior)
