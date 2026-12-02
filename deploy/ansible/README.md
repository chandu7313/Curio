# Curio — Ansible

Configures the Curio EC2 server and deploys the backend. Terraform
(`deploy/terraform`) creates the server; Ansible sets up what runs on it.

| Role        | What it manages |
|-------------|-----------------|
| `common`    | Base packages, UTC timezone, 2 GB swap |
| `docker`    | Docker Engine + Compose plugin from Docker's apt repo, log rotation (10 MB × 3 per container), `ubuntu` in the `docker` group |
| `curio_app` | Syncs `backend_django/` and `deploy/` to `/opt/curio`, checks `.env`, builds and starts the Compose stack, waits for the HTTPS health check |
| `nagios`    | Nagios Core 4 monitoring: 17 checks on the server, containers, public API and Puppet; password-protected web UI on localhost:8080 |
| `puppet`    | Installs masterless Puppet and runs `deploy/puppet` every 30 min to enforce SSH hardening, security updates, `.env` permissions, `ufw` and core services ([details](../puppet/README.md)) |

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
ansible-playbook site.yml --tags nagios          # monitoring only
ansible-playbook site.yml --tags puppet          # Puppet code + timer
```

## Nagios monitoring

Nagios runs on the Curio server and checks it every 1–5 minutes.

| Host | Check | Alerts when |
|------|-------|-------------|
| `curio-api` | API health over HTTPS | `/api/v1/health` isn't 200 + `"healthy"`, or takes > 5 s |
| `curio-api` | TLS certificate expiry | certificate expires in < 21 days (critical < 7) |
| `curio-api` | HTTP redirects to HTTPS | port 80 stops returning 308 |
| `curio-prod` | Docker containers | backend, postgres or caddy not running / unhealthy |
| `curio-prod` | PostgreSQL | database stops accepting connections |
| `curio-prod` | Disk space, Memory, Swap, CPU load | free disk < 20 %, available memory < 15 %, swap < 50 % free, high load |
| `curio-prod` | Processes, Zombie processes, SSH | too many processes, zombies, sshd down |
| `curio-prod` | Security updates, Reboot required | pending security patches, kernel/libc update waiting for a reboot |
| `curio-prod` | Puppet baseline | Puppet hasn't run for 90 min (critical 3 h) or its last run had failures |

**Open the dashboard.** The UI only listens on the server's localhost, so
open an SSH tunnel and browse to it:

```bash
ssh -i ~/.ssh/curio_ec2 -N -L 8080:127.0.0.1:8080 ubuntu@54.206.13.236
# then open http://localhost:8080/nagios4/
```

User `nagiosadmin`; the password was generated on first run and saved to
`deploy/ansible/credentials/nagiosadmin` on your machine (gitignored):

```bash
cat deploy/ansible/credentials/nagiosadmin
```

**Security.** Nagios' Apache listens on `127.0.0.1:8080` only (Caddy keeps
80/443), every page needs the login, and the container check runs through one
root-owned script allowed in `/etc/sudoers.d/nagios-curio` — the `nagios`
user is not in the `docker` group.

**Alerts.** Problems show in the dashboard. Email alerts are off because EC2
blocks outbound port 25; to turn them on, configure an SMTP relay (for example
Amazon SES) on the server, then set `nagios_notifications_enabled: true` and
`nagios_contact_email` in `group_vars/curio/main.yml`.

Nagios runs on the server it watches, so if the whole instance goes down it
can't report that; pair it with an outside uptime check if you need that.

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
