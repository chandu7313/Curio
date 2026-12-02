# @summary SSH: key-only login, no root, no X11.
#
# Ubuntu 24.04 starts sshd through ssh.socket, so the socket is what stays
# enabled; config changes reload the running daemon.
class curio_baseline::ssh {
  file { '/etc/ssh/sshd_config.d/10-curio-hardening.conf':
    ensure       => file,
    owner        => 'root',
    group        => 'root',
    mode         => '0644',
    content      => @(CONF),
      # Managed by Puppet (deploy/puppet/modules/curio_baseline) — local edits are reverted.
      PasswordAuthentication no
      KbdInteractiveAuthentication no
      PermitRootLogin no
      X11Forwarding no
      | CONF
    validate_cmd => '/usr/sbin/sshd -t -f %',
    notify       => Exec['curio-reload-sshd'],
  }

  exec { 'curio-reload-sshd':
    command     => '/usr/bin/systemctl try-reload-or-restart ssh.service',
    refreshonly => true,
  }

  service { 'ssh.socket':
    ensure => running,
    enable => true,
  }
}
