# Curio — Ansible

Configures the Curio EC2 server and deploys the backend. Terraform
(`deploy/terraform`) creates the server; Ansible sets up what runs on it.

| Role        | What it manages |
|-------------|-----------------|
| `common`    | Base packages, UTC timezone, automatic security updates, 2 GB swap, SSH hardening (keys only, no root login, no X11) |
| `docker`    | Docker Engine + Compose plugin from Docker's apt repo, log rotation (10 MB × 3 per container), `ubuntu` in the `docker` group |
| `curio_app` | Syncs `backend_django/` and `deploy/` to `/opt/curio`, checks `.env`, builds and starts the Compose stack, waits for the HTTPS health check |

Every task is idempotent: running the playbook again on an up-to-date server
reports `changed=0`.

## Setup (once)

```bash
python3 -m pip install --user ansible-core
cd deploy/ansible
ansible-galaxy collection install -r requirements.yml -p collections
```

Needs `~/.ssh/curio_ec2` and SSH access from your IP (see
`ssh_allowed_cidrs` in `deploy/terraform/terraform.tfvars`).

## Use

```bash
cd deploy/ansible
ansible-playbook site.yml --check --diff   # preview changes
ansible-playbook site.yml                  # configure server + deploy
ansible-playbook site.yml --tags app       # deploy code only (same as deploy.sh)
ansible-playbook site.yml --tags common,docker   # server config only
```

## Secrets

By default Ansible leaves the existing `/opt/curio/.env` alone and only checks
that it exists. To have Ansible write it instead (for example on a fresh
server):

```bash
cp group_vars/curio/vault.yml.example group_vars/curio/vault.yml
# fill in the values, then:
ansible-vault encrypt group_vars/curio/vault.yml
ansible-playbook site.yml -e curio_app_manage_env=true --ask-vault-pass
```

`vault.yml` is gitignored. Don't change `vault_postgres_password` on a server
that already has data — Postgres keeps the password it was created with.

## Rebuilding the server from scratch

```bash
terraform -chdir=../terraform apply      # new instance
# update ansible_host in inventory/hosts.yml if the IP changed
ansible-playbook site.yml -e curio_app_manage_env=true --ask-vault-pass
```

## Notes

- The Compose project is named `docker` because that's how the stack was first
  started. Keep `curio_app_compose_project` as is, or Compose will try to
  create a second copy of the containers.
- Log rotation applies to containers when they are (re)created, so the
  current ones pick it up on their next rebuild.
- GitHub Actions still deploys with `deploy/deploy.sh` (the same steps as
  `--tags app`).
