# Curio — masterless Puppet entry point.
# Applied on the server every 30 minutes by curio-puppet.timer:
#   puppet apply --modulepath=/etc/curio-puppet/modules /etc/curio-puppet/manifests/site.pp
node default {
  include curio_baseline
}
