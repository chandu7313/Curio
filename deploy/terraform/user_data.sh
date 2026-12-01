#!/bin/bash
set -e

echo "=== Bootstrapping Curio Cloud Server ==="

# 2 GB swap so Docker image builds don't OOM on small instances
if [ ! -f /swapfile ]; then
  fallocate -l 2G /swapfile
  chmod 600 /swapfile
  mkswap /swapfile
  swapon /swapfile
  echo '/swapfile none swap sw 0 0' >> /etc/fstab
fi

# Update package lists and install pre-requisites
apt-get update -y
apt-get install -y ca-certificates curl gnupg lsb-release git

# Install official Docker CE
install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | gpg --dearmor -o /etc/apt/keyrings/docker.gpg
chmod a+r /etc/apt/keyrings/docker.gpg

echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
  $(lsb_release -cs) stable" | tee /etc/apt/sources.list.d/docker.list > /dev/null

apt-get update -y
apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

systemctl enable docker
systemctl start docker

# Add ubuntu user to docker group
usermod -aG docker ubuntu

# Setup Curio deployment directory
mkdir -p /opt/curio
chown ubuntu:ubuntu /opt/curio
touch /var/lib/cloud/instance/curio-bootstrap-done

echo "Docker and Docker Compose installed successfully."

