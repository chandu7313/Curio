# @summary Automatic daily security updates.
class curio_baseline::updates {
  package { 'unattended-upgrades':
    ensure => installed,
  }

  file { '/etc/apt/apt.conf.d/20auto-upgrades':
    ensure  => file,
    owner   => 'root',
    group   => 'root',
    mode    => '0644',
    content => @(CONF),
      // Managed by Puppet (deploy/puppet/modules/curio_baseline)
      APT::Periodic::Update-Package-Lists "1";
      APT::Periodic::Unattended-Upgrade "1";
      | CONF
    require => Package['unattended-upgrades'],
  }
}
