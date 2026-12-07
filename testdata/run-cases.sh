#!/usr/bin/env bash
# run-cases.sh: prove that the checks catch what they are meant to catch.
#
# Each folder under testdata/cases holds apply.sh, which changes a copy of
# the template in one way, and expect, which holds either PASS (make check
# must succeed) or a line of text that make check must print as it fails.
# A case with a command file runs that instead of make check.
# scripts/init.sh deletes testdata/, because these cases test the template.
#
#   testdata/run-cases.sh            every case
#   testdata/run-cases.sh public-link  one case
set -euo pipefail

cd "$(dirname "$0")/.."
here="$(pwd)"
work="$(mktemp -d "${TMPDIR:-/tmp}/site-cases.XXXXXX")"
trap 'rm -rf -- "$work"' EXIT

cases=("$@")
if [[ ${#cases[@]} -eq 0 ]]; then
  for d in testdata/cases/*/; do cases+=("$(basename "$d")"); done
fi

failed=0
for name in "${cases[@]}"; do
  dir="$here/testdata/cases/$name"
  [[ -x "$dir/apply.sh" && -f "$dir/expect" ]] || { echo "no such case: $name" >&2; exit 2; }
  copy="$work/$name"
  # A clone keeps the git history that Hugo reads for page dates.
  git clone -q "$here" "$copy"
  # Bring in uncommitted changes too, so the cases test the working tree.
  # shellcheck disable=SC2016 # the inner shell expands $1 and $2
  (cd "$here" && git ls-files -z --modified --others --exclude-standard) \
    | (cd "$here" && xargs -0 -I{} sh -c 'mkdir -p "$1/$(dirname "$2")" && cp "$2" "$1/$2"' _ "$copy" {}) || true
  (cd "$here" && git ls-files -z --deleted) | (cd "$copy" && xargs -0 rm -f --) || true
  expect="$(head -n 1 "$dir/expect")"
  if ! (cd "$copy" && bash "$dir/apply.sh") > "$work/$name.apply.log" 2>&1; then
    echo "FAIL $name: apply.sh did not run"; sed 's/^/    /' "$work/$name.apply.log"; failed=1; continue
  fi
  set +e
  if [[ -f "$dir/command" ]]; then
    # A case may run part of the check on its own, to prove that one layer
    # catches the problem even when an earlier layer is bypassed.
    (cd "$copy" && CHECK_DIR="$work/$name.build" HUGO="${HUGO:-hugo}" bash "$dir/command") > "$work/$name.log" 2>&1
  else
    (cd "$copy" && make --no-print-directory check CHECK_DIR="$work/$name.build" HUGO="${HUGO:-hugo}") > "$work/$name.log" 2>&1
  fi
  status=$?
  set -e
  if [[ "$expect" == PASS ]]; then
    if [[ $status -eq 0 ]]; then echo "ok   $name (passes)"; else
      echo "FAIL $name: expected make check to pass"; sed 's/^/    /' "$work/$name.log"; failed=1; fi
  elif [[ $status -ne 0 ]] && grep -qF -- "$expect" "$work/$name.log"; then
    echo "ok   $name (caught)"
  else
    echo "FAIL $name: expected make check to fail with: $expect"; sed 's/^/    /' "$work/$name.log"; failed=1
  fi
done
exit $failed
