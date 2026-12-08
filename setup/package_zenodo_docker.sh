#!/usr/bin/env bash
# Package the experiments' Docker images for Zenodo (record 2).
#
# All images go into one `docker save` archive, so the layers they share are stored once;
# it is compressed and split into parts (Zenodo uploads are easier in pieces).
#
# Usage (on moray, in tmux -- this takes hours):
#   bash package_docker.sh
# Environment: OUT (default /data/zenodo-docker), PART_SIZE (default 20G), LEVEL (zstd, default 10)
#
# To load the images again:
#   cat dredd-webgpu-testing-images.tar.zst.part-* | zstd -dc | docker load
set -uo pipefail

OUT="${OUT:-/data/zenodo-docker}"
PART_SIZE="${PART_SIZE:-20G}"
LEVEL="${LEVEL:-10}"
IMAGES=(
  dredd-webgpu-testing:reachability-stability   # RQ1(a): reachability, cache experiment, CTS listing
  dredd-webgpu-testing:mutants                  # RQ1(b) survival and RQ2 fuzzing
  dredd-webgpu-testing:wgslsmith                # RQ2: replaying fuzzer programs for reach
  dredd-webgpu-testing:reduce                   # RQ3: Perses, C-Vise, WGSL passes
)
NAME=dredd-webgpu-testing-images.tar.zst
mkdir -p "$OUT"

# manifest: what is in the archive, to check a loaded image is the one used for the paper
{
  echo "# Docker images in $NAME (docker save of all four; load with:"
  echo "#   cat $NAME.part-* | zstd -dc | docker load)"
  echo "# tag | image ID | created | size"
  for img in "${IMAGES[@]}"; do
    docker image inspect -f "$img | {{.Id}} | {{.Created}} | {{.Size}}" "$img" || { echo "missing image: $img" >&2; exit 1; }
  done
} > "$OUT/IMAGES.txt"
cat "$OUT/IMAGES.txt"

echo "== saving and compressing ($(date '+%F %T'))"
rm -f "$OUT/$NAME".part-*
docker save "${IMAGES[@]}" | zstd -T0 -"$LEVEL" -q | split -b "$PART_SIZE" -d -a 2 - "$OUT/$NAME.part-"
status=("${PIPESTATUS[@]}")
if [[ "${status[*]}" != "0 0 0" ]]; then
  echo "!! save/compress/split failed: exit codes ${status[*]}"; exit 1
fi
ls -lh "$OUT/$NAME".part-* | awk '{print $5, $9}'

echo "== checking the parts decompress and form a complete archive ($(date '+%F %T'))"
# (pipefail, set above, makes the substitution fail if any stage of the pipeline fails;
# PIPESTATUS cannot be read from outside a $( ... ))
if ! n=$(cat "$OUT/$NAME".part-* | zstd -dc | tar -t | wc -l); then
  echo "!! check failed: the parts do not decompress into a complete archive"; exit 1
fi
echo "   ok: $n entries"

( cd "$OUT" && sha256sum -- "$NAME".part-* IMAGES.txt > SHA256SUMS )
echo "total: $(du -ch "$OUT/$NAME".part-* | tail -1 | cut -f1) in $(ls "$OUT/$NAME".part-* | wc -l) parts ($(date '+%F %T'))"
echo "all done"