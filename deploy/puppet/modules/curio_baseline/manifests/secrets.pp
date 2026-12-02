# @summary Keep the app's secrets file private (owner-only, 0600).
#
# Only fixes permissions when the file exists — Puppet never creates or
# reads .env, so it can't leak or blank the secrets.
class curio_baseline::secrets {
  $env_file = "${curio_baseline::app_dir}/.env"
  $owner    = $curio_baseline::app_user

  exec { 'curio-env-permissions':
    command  => "/usr/bin/chown ${owner}:${owner} '${env_file}' && /usr/bin/chmod 0600 '${env_file}'",
    onlyif   => "/usr/bin/test -f '${env_file}' && /usr/bin/test \"\$(/usr/bin/stat -c '%a:%U:%G' '${env_file}')\" != '600:${owner}:${owner}'",
    provider => shell,
  }
}
