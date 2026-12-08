#!/usr/bin/env bash
# Package the paper's data and code for Zenodo (record 1: data + code; the Docker images
# are packaged separately).
#
# Every archive holds paths relative to the repository root, so extracting them all in a
# checkout recreates the layout figures_for_paper.sh expects:
#   for f in *.tar.zst; do tar -I zstd -xf "$f"; done
#
# Usage (on moray, from the repository root, in tmux -- the raw runs take a while):
#   bash package_zenodo.sh
# Environment: OUT (default /data/zenodo-staging), BACKUP (default /data/aws-backup),
#              LEVEL (zstd level, default 10)
# Rerunning skips archives that already exist and passed their check; delete one to rebuild it.
set -uo pipefail

OUT="${OUT:-/data/zenodo-staging}"
BACKUP="${BACKUP:-/data/aws-backup}"
LEVEL="${LEVEL:-10}"
mkdir -p "$OUT"
[[ -f icst_2027_experiments/figures_for_paper.sh ]] || { echo "run from the repository root" >&2; exit 1; }
FAILED=0

# archive NAME [tar options and paths...]: tar the paths, compress, then check that the archive
# decompresses and holds as many files as the sources
archive() {
  local name="$1"; shift
  local dest="$OUT/$name.tar.zst"
  if [[ -f "$dest.ok" ]]; then echo "== $name: done, skipped"; return; fi
  echo "== $name ($(date '+%F %T'))"
  rm -f "$dest"
  if ! tar -cf - "$@" | zstd -T0 -"$LEVEL" -q -o "$dest"; then
    echo "!! $name: tar/zstd failed"; FAILED=1; return
  fi
  local in_archive
  in_archive=$(zstd -dc "$dest" | tar -tvf - | grep -c '^-')
  if [[ ${PIPESTATUS[0]} -ne 0 ]]; then echo "!! $name: archive does not decompress"; FAILED=1; return; fi
  echo "   $(du -h "$dest" | cut -f1), $in_archive files"
  echo "$in_archive" > "$dest.ok"
}

# source file count, for comparison with the archive (printed side by side)
count() { find "$@" -type f 2>/dev/null | wc -l; }

# ---- code -------------------------------------------------------------------
if [[ -n "$(git status --porcelain --untracked-files=no)" ]]; then
  echo "!! uncommitted changes: commit them (and tag the commit) before packaging the code"; FAILED=1
elif [[ ! -f "$OUT/code.tar.zst.ok" ]]; then
  echo "== code ($(git rev-parse --short HEAD) $(git describe --tags --always))"
  git archive --format=tar --prefix=dredd-webgpu-testing/ HEAD | zstd -T0 -19 -q -o "$OUT/code.tar.zst" \
    && zstd -tq "$OUT/code.tar.zst" && git rev-parse HEAD > "$OUT/code.tar.zst.ok"
fi

# ---- paper outputs and analysis inputs --------------------------------------
archive paper-generated icst_2027_experiments/generated
echo "   sources: $(count icst_2027_experiments/generated) files"

# everything under results/reachability except the raw runs (packaged one per run below)
archive reachability-analysis --exclude='results/reachability/raw/isolated/run-*' \
  --exclude='results/reachability/raw/shared-v2' --exclude='results/reachability/raw/isolated-archives' \
  results/reachability
[[ -d results/cts-listing ]] && archive cts-listing results/cts-listing

# ---- RQ1(a): raw reachability runs ------------------------------------------
for d in results/reachability/raw/isolated/run-*/; do
  r=$(basename "$d"); archive "reach-isolated-$r" "$d"; echo "   sources: $(count "$d") files"
done
# the two isolated repeats kept in an archive: copied as they are
a=results/reachability/raw/isolated-archives/results-webgpu-shader-run-20261027.tar.zst
if [[ ! -f "$OUT/$(basename "$a").ok" ]]; then
  echo "== $(basename "$a"): copying"
  cp "$a" "$OUT/" && zstd -tq "$OUT/$(basename "$a")" && touch "$OUT/$(basename "$a").ok" \
    || { echo "!! copy of $a failed its check"; FAILED=1; }
fi
for d in results/reachability/raw/shared-v2/run-*/; do
  r=$(basename "$d"); archive "reach-shared-$r" "$d"; echo "   sources: $(count "$d") files"
done
archive cache-experiment-3 results/cache-experiment-3
echo "   sources: $(count results/cache-experiment-3) files"

# ---- RQ1(b): survival -------------------------------------------------------
archive survival-summaries results/cts-survival
# per-mutant output of runs 1, 2, 3 and 5 (run 4's was not kept), from the instance backups,
# placed under results/cts-survival/per-mutant/ so it does not overwrite the summaries
for d in "$BACKUP"/*/results/mutant-killing/run?_24h; do
  r=$(basename "$d")
  archive "survival-per-mutant-$r" -C "$(dirname "$d")" \
    --transform "s|^$r|results/cts-survival/per-mutant/$r|" "$r"
  echo "   sources: $(count "$d") files"
done

# ---- RQ2 and RQ3 ------------------------------------------------------------
archive fuzz-survivors-72h results/fuzz/run_72h
archive fuzz-unreached-72h results/fuzz/unreached-24h*
archive reduction results/reduce

# ---- checksums --------------------------------------------------------------
( cd "$OUT" && sha256sum -- *.tar.zst > SHA256SUMS )
echo
ls -lh "$OUT"/*.tar.zst | awk '{print $5, $9}'
echo "total: $(du -ch "$OUT"/*.tar.zst | tail -1 | cut -f1) in $(ls "$OUT"/*.tar.zst | wc -l) files"
[[ $FAILED -eq 0 ]] && echo "all archives built and checked" || echo "!! some archives failed: see the !! lines above"