# @summary Host firewall (ufw) as a second layer behind the AWS security group.
#
# Deny inbound by default, allow only the listed TCP ports. Docker publishes
# 80/443 through its own iptables chains, which ufw doesn't block.
class curio_baseline::firewall {
  $ports = $curio_baseline::allowed_tcp_ports

  package { 'ufw':
    ensure => installed,
  }

  Exec {
    path     => ['/usr/sbin', '/usr/bin', '/sbin', '/bin'],
    provider => shell,
    require  => Package['ufw'],
  }

  exec { 'ufw-default-deny-incoming':
    command => 'ufw default deny incoming',
    unless  => "ufw status verbose | grep -q 'deny (incoming)'",
  }

  exec { 'ufw-default-allow-outgoing':
    command => 'ufw default allow outgoing',
    unless  => "ufw status verbose | grep -q 'allow (outgoing)'",
  }

  # Rules must exist before the firewall is switched on (never lock out SSH).
  $ports.each |Integer $port| {
    exec { "ufw-allow-${port}-tcp":
      command => "ufw allow ${port}/tcp comment 'Managed by Puppet'",
      unless  => "grep -qE -- '-A ufw-user-input -p tcp --dport ${port} -j ACCEPT' /etc/ufw/user.rules",
      before  => Exec['ufw-enable'],
    }
  }

  exec { 'ufw-enable':
    command => 'ufw --force enable',
    unless  => "ufw status | grep -q '^Status: active'",
    require => [Exec['ufw-default-deny-incoming'], Exec['ufw-default-allow-outgoing']],
  }
}
