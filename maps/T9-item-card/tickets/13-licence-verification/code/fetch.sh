#!/bin/bash
# fetch each URL directly (no proxy), save raw body + record UTC time and HTTP code. Small pages only (max 3 MB).
cd "$(dirname "$0")/../evidence"
while IFS='|' read -r id url; do
  [ -z "$id" ] && continue
  t=$(date -u +%FT%TZ)
  code=$(curl --noproxy '*' -sSL -m 25 --max-filesize 3000000 -A 'Mozilla/5.0 (licence-check research; contact internal)' -o "$id.raw" -w '%{http_code} %{content_type} %{size_download}' "$url" 2>"$id.err")
  echo "$id|$url|$t|$code" >> fetch-log.txt
done < ../code/urls.txt
