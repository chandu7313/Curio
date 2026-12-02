# @summary Security baseline for the Curio server, enforced continuously.
#
# Ansible installs and deploys; this module keeps the baseline from drifting.
# Every setting here is owned by Puppet only (Ansible no longer sets it).
#
# @param app_dir Where the Curio app and its .env live.
# @param app_user Owner of the app files.
# @param allowed_tcp_ports Inbound TCP ports ufw allows (AWS security group is the outer layer).
# @param services Services that must stay enabled and running.
# @param manage_firewall Whether to manage ufw.
class curio_baseline (
  String[1] $app_dir = '/opt/curio',
  String[1] $app_user = 'ubuntu',
  Array[Integer[1, 65535]] $allowed_tcp_ports = [22, 80, 443],
  Array[String[1]] $services = ['docker', 'nagios4', 'apache2'],
  Boolean $manage_firewall = true,
) {
  contain curio_baseline::ssh
  contain curio_baseline::updates
  contain curio_baseline::secrets
  contain curio_baseline::services

  if $manage_firewall {
    contain curio_baseline::firewall
  }
}
