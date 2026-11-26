#!/bin/sh
# 在 H100 节点上以 root 执行；非凭据配置源来自共享 docs。
set -eu

if [ "$(id -u)" -ne 0 ]; then
  echo "run as root" >&2
  exit 1
fi

src=/nas/nas8/users/wzc/docs/server/network
install -o root -g root -m 644 "$src/cluster-proxy.env" /etc/cluster-proxy.env
install -o root -g root -m 755 "$src/cluster-proxy-on" /usr/local/bin/cluster-proxy-on
install -o root -g root -m 755 "$src/cluster-proxy-off" /usr/local/bin/cluster-proxy-off
install -o root -g root -m 755 "$src/cli-with-proxy" /usr/local/libexec/cluster-cli/cli-with-proxy
