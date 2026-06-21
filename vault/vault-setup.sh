#!/bin/bash
# GridShield - Vault Setup Script
# Run this after starting Vault to store application secrets.
#
# Prerequisites:
#   - Vault server running (docker run -d --cap-add=IPC_LOCK -p 8200:8200 vault:latest server -dev)
#   - VAULT_ADDR and VAULT_TOKEN environment variables set
#
# Usage: ./vault-setup.sh

set -e

echo "🔐 GridShield Vault Setup"
echo "========================="

# Default dev-mode settings
export VAULT_ADDR="${VAULT_ADDR:-http://127.0.0.1:8200}"
export VAULT_TOKEN="${VAULT_TOKEN:-root}"

echo "Vault Address: $VAULT_ADDR"

# Step 1: Enable KV secrets engine (v2)
echo ""
echo "📦 Enabling KV secrets engine..."
vault secrets enable -path=secret -version=2 kv 2>/dev/null || echo "KV engine already enabled"

# Step 2: Store database credentials
echo ""
echo "💾 Storing database credentials..."
vault kv put secret/gridshield/db \
  host="postgres" \
  port="5432" \
  database="gridshield" \
  user="gridshield" \
  password="gridshield123"

echo "✅ Database credentials stored at secret/gridshield/db"

# Step 3: Store application secrets
echo ""
echo "💾 Storing application secrets..."
vault kv put secret/gridshield/app \
  flask_secret_key="super-secret-key-change-in-production" \
  jwt_secret="jwt-secret-change-in-production"

echo "✅ Application secrets stored at secret/gridshield/app"

# Step 4: Apply read-only policy
echo ""
echo "📋 Applying read-only policy..."
vault policy write gridshield-readonly vault-policy.hcl

echo "✅ Policy 'gridshield-readonly' applied"

# Step 5: Create a token with the policy
echo ""
echo "🔑 Creating application token..."
APP_TOKEN=$(vault token create -policy=gridshield-readonly -format=json | jq -r '.auth.client_token')
echo "✅ Application token: $APP_TOKEN"
echo ""
echo "Use this token in your application's VAULT_TOKEN environment variable."

# Step 6: Verify secrets
echo ""
echo "🔍 Verifying secrets..."
vault kv get secret/gridshield/db

echo ""
echo "🎉 Vault setup complete!"
echo ""
echo "To use in docker-compose, add these environment variables:"
echo "  VAULT_ADDR=http://vault:8200"
echo "  VAULT_TOKEN=$APP_TOKEN"
