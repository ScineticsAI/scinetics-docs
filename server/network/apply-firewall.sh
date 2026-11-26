#!/bin/bash
set -euo pipefail
PORT=28647
ALLOW_FILE=/etc/mihomo/clients.allow

while iptables -L INPUT -n --line-numbers | awk -v p="dpt:"$PORT '$0 ~ p {print $1; exit}' | grep -q .; do
  line=$(iptables -L INPUT -n --line-numbers | awk -v p="dpt:"$PORT '$0 ~ p {print $1; exit}')
  iptables -D INPUT "$line"
done

iptables -I INPUT 1 -s 127.0.0.1/32 -p tcp -m tcp --dport "$PORT" -j ACCEPT
idx=2
if [[ -f "$ALLOW_FILE" ]]; then
  while read -r cidr || [[ -n "${cidr:-}" ]]; do
    cidr="${cidr%%#*}"
    cidr="${cidr//[[:space:]]/}"
    [[ -z "$cidr" ]] && continue
    iptables -I INPUT "$idx" -s "$cidr" -p tcp -m tcp --dport "$PORT" -j ACCEPT
    idx=$((idx + 1))
  done < "$ALLOW_FILE"
fi
iptables -A INPUT -p tcp -m tcp --dport "$PORT" -j DROP
