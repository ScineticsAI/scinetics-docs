#!/bin/bash
# usage: fetch2.sh urlfile [proxy]
cd "$(dirname "$0")/../evidence"
while IFS='|' read -r id url; do
  [ -z "$id" ] && continue
  t=$(date -u +%FT%TZ)
  if [ -n "$2" ]; then PX="-x $2"; else PX="--noproxy ,"; fi
  code=$(curl $PX -sSL -m 25 --max-filesize 3000000 -A 'Mozilla/5.0 (licence-check research)' -o "$id.raw" -w '%{http_code} %{content_type} %{size_download}' "$url" 2>"$id.err")
  echo "$id|$url|$t|$code|$([ -n "$2" ] && echo proxy || echo direct)" >> fetch-log2.txt
done < "$OLDPWD/$1"
