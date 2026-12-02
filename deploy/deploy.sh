#!/usr/bin/env bash
# Redeploy the Curio backend to the EC2 host created by deploy/terraform.
#
#   ./deploy/deploy.sh            # sync code, rebuild, restart, health-check
#
# Requires: ~/.ssh/curio_ec2 and /opt/curio/.env already on the server
# (secrets never leave it). Host and domain come from the terraform outputs,
# or from CURIO_HOST / CURIO_DOMAIN when set (GitHub Actions CD sets them).
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TF_DIR="$ROOT/deploy/terraform"
KEY="${CURIO_SSH_KEY:-$HOME/.ssh/curio_ec2}"

HOST_IP="${CURIO_HOST:-$(terraform -chdir="$TF_DIR" output -raw server_public_ip)}"
DOMAIN="${CURIO_DOMAIN:-$(terraform -chdir="$TF_DIR" output -raw curio_domain)}"
SSH="ssh -i $KEY -o BatchMode=yes -o ConnectTimeout=20"

echo "→ Syncing backend and deploy config to $HOST_IP"
rsync -az --delete -e "$SSH" \
  --exclude '__pycache__' --exclude '*.pyc' --exclude '.env' \
  --exclude 'venv' --exclude '.venv' --exclude 'staticfiles' --exclude '*.sqlite3' \
  "$ROOT/backend_django" "ubuntu@$HOST_IP:/opt/curio/"
rsync -az --delete -e "$SSH" --exclude 'terraform' --exclude 'ansible' --exclude 'puppet' "$ROOT/deploy" "ubuntu@$HOST_IP:/opt/curio/"

echo "→ Rebuilding and restarting containers"
$SSH "ubuntu@$HOST_IP" 'cd /opt/curio && test -f .env && \
  docker compose --env-file .env -f deploy/docker/docker-compose.prod.yml up -d --build --remove-orphans && \
  docker image prune -f >/dev/null'

echo "→ Waiting for https://$DOMAIN/api/v1/health"
for _ in $(seq 1 24); do
  if curl -fsS --max-time 5 "https://$DOMAIN/api/v1/health" | grep -q '"healthy"'; then
    echo "✓ Curio backend is healthy at https://$DOMAIN"
    exit 0
  fi
  sleep 5
done
echo "✗ Health check timed out. Inspect: $SSH ubuntu@$HOST_IP 'docker logs curio-backend-prod --tail 100'" >&2
exit 1
