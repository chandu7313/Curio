# @summary Core services stay enabled at boot and running.
class curio_baseline::services {
  service { $curio_baseline::services:
    ensure => running,
    enable => true,
  }
}
