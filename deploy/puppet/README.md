# Curio — Puppet (masterless)

Puppet keeps the Curio server's security baseline from drifting. It runs on
the server every 30 minutes (`curio-puppet.timer`) with `puppet apply` — no
Puppet server or certificates. If someone changes one of these settings by
hand, the next run puts it back.

| Class | Enforces |
|-------|----------|
| `curio_baseline::ssh` | Key-only SSH, no root login, no X11 (`/etc/ssh/sshd_config.d/10-curio-hardening.conf`); `ssh.socket` enabled |
| `curio_baseline::updates` | `unattended-upgrades` installed and daily security updates on |
| `curio_baseline::secrets` | `/opt/curio/.env` stays `0600`, owned by `ubuntu` (never created or read) |
| `curio_baseline::services` | `docker`, `nagios4`, `apache2` enabled and running |
| `curio_baseline::firewall` | `ufw`: deny inbound by default, allow only 22/80/443 |

**Who owns what.** Ansible (`deploy/ansible`) installs packages, deploys the
app and sets up Nagios. Puppet owns only the settings above, and Ansible no
longer touches them, so the two tools never fight. Ansible's `puppet` role
installs Puppet, copies this folder to `/etc/curio-puppet` and sets up the
timer.

## Use

```bash
# Push code changes to the server and apply them
cd deploy/ansible && ansible-playbook site.yml --tags puppet

# On the server
sudo systemctl start curio-puppet.service          # run now
systemctl list-timers curio-puppet.timer            # next run
sudo journalctl -u curio-puppet.service -n 50       # what it changed
sudo puppet apply --noop --modulepath=/etc/curio-puppet/modules \
  /etc/curio-puppet/manifests/site.pp               # preview, change nothing
```

Nagios watches it: the **Puppet baseline** check warns if Puppet hasn't run
for 90 minutes (critical at 3 hours) or if a run had failures.

## Notes

- Uses Ubuntu's `puppet-agent` 8.4 package (open source), not Perforce's
  commercial builds.
- `ufw` is a second layer behind the AWS security group, which still limits
  SSH to your IP. Docker publishes 80/443 through its own iptables chains.
- CI runs `puppet parser validate` and `puppet-lint` on every push.
