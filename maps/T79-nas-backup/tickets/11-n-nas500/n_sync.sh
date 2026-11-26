#!/bin/bash
# Runs on h01 (piped over ssh). Copies N-pool /mnt/n01/nasN/users/wzc/* into the new NAS private area.
# Resumable: finished entries leave a marker; rerun skips them. No deletes, no source writes.
set -u
D=/mnt/nfsdata/users/wzc/n-pool
mountpoint -q /mnt/nfsdata || { echo "FATAL nfsdata not mounted"; exit 2; }
umask 077
mkdir -p "$D/.state/done" "$D/.state/log"
chmod 700 "$D"
export D
copy_one() {
  vol=$1; name=$2
  key="${vol}__$(printf '%s' "$name" | tr '/ ' '__')"
  [ -e "$D/.state/done/$key" ] && return 0
  src="/mnt/n01/$vol/users/wzc/$name"
  dst="$D/$vol/users/wzc/"
  mkdir -p "$dst"
  nice -n 19 rsync -aH --sparse --partial --partial-dir=.rsync-partial --timeout=300 -- "$src" "$dst" >"$D/.state/log/$key.log" 2>&1
  rc=$?
  if [ $rc -eq 0 ] || [ $rc -eq 24 ] || [ $rc -eq 23 ]; then
    echo "rc=$rc" >"$D/.state/done/$key"
    echo "$(date -u +%FT%TZ) DONE $key rc=$rc"
  else
    echo "$(date -u +%FT%TZ) FAIL $key rc=$rc (will retry on next start)"
    return 1
  fi
}
export -f copy_one
list=$(mktemp)
for vol in nas3 nas7 nas2 nas4 nas8 nas5 nas6; do
  r="/mnt/n01/$vol/users/wzc/"
  timeout 60 find "$r" -mindepth 1 -maxdepth 1 -printf "$vol\t%f\n" 2>/dev/null >>"$list" || echo "$(date -u +%FT%TZ) SKIP $vol (list timeout/unreachable)"
done
total=$(wc -l <"$list"); echo "$(date -u +%FT%TZ) START entries=$total parallel=10"
tr '\n' '\0' <"$list" | xargs -0 -P 10 -I{} bash -c 'IFS=$'"'"'\t'"'"' read -r v n <<<"$1"; copy_one "$v" "$n"' _ {}
rc=$?
done_n=$(ls "$D/.state/done" | wc -l)
echo "$(date -u +%FT%TZ) END xargs_rc=$rc done_markers=$done_n of_listed=$total"
[ $rc -eq 0 ] && echo "COMPLETE"
exit $rc
