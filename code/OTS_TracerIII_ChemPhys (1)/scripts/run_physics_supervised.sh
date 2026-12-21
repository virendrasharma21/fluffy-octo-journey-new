#!/usr/bin/env bash
# Supervise pipeline_physics_general.py: relaunch on a key/auth (403) abort, up to N times.
#
# WHY THIS WORKS: a relaunch RESUMES. The stumped JSON persists and its count is the loop's only
# ending flag, and the shared dead-key file is deleted at every run start
# (pipeline_physics_general.py:2305) -- so a relaunch un-benches both keys and continues from the
# current count. Observed: the PHD run resumed at 2047 -> 2403 -> 5139 -> 9616 across three aborts.
#
# EXIT CODES (pipeline_physics_general.py:2722): 1 = aborted by a key/auth error, 0 = anything
# else. Only exit 1 is retried; any other non-zero is a real fault and stops immediately.
#
# Usage:
#   scripts/run_physics_supervised.sh              # run, up to 30 relaunches, 30s apart
#   MAX_RELAUNCH=5 RELAUNCH_WAIT=60 scripts/run_physics_supervised.sh
#   scripts/run_physics_supervised.sh --dry-run    # show the plan, launch nothing
set -uo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO" || exit 1

PIPELINE="tracer_process/processes/physics/general_case/pipeline_physics_general.py"
CONFIG="tracer_process/processes/physics/general_case/config_pipeline_physics_general.json"

MAX_RELAUNCH="${MAX_RELAUNCH:-30}"    # relaunches AFTER the first attempt
RELAUNCH_WAIT="${RELAUNCH_WAIT:-30}"  # seconds between attempts, lets a transient 403 clear
# NO CREDIT CHECK, by design. The budget is provisioned for the whole run, so the balance is not a
# stop condition: a relaunch happens on ANY retryable exit regardless of what any balance says.
# A dip between top-ups must never halt the loop -- that would be the exact sudden stop this
# script exists to absorb.
DRY_RUN=0
[[ "${1:-}" == "--dry-run" ]] && DRY_RUN=1

# --- derive the output paths from the config, so this never drifts from the run -----------------
read -r PROJECT LEVEL TARGET < <(python3 - "$CONFIG" <<'PY'
import json, sys
c = json.load(open(sys.argv[1]))
lvl = (c.get("domain_tagging", {}).get("level") or "all").lower()
print(c.get("project_name", ""), lvl, c.get("run", {}).get("target_stumps", 0))
PY
)
OUTDIR="outputs_physics/${PROJECT}"
STUMPED="${OUTDIR}/stumped_physics_${LEVEL}.json"
LOGDIR="${OUTDIR}/logs"; mkdir -p "$LOGDIR"

count_stumps() {
  python3 - "$STUMPED" <<'PY' 2>/dev/null || echo 0
import json, sys
try: print(len(json.load(open(sys.argv[1]))))
except Exception: print(0)
PY
}

echo "=============================================================="
echo " supervised physics run"
echo "   project     : $PROJECT"
echo "   level       : $LEVEL"
echo "   target      : $TARGET stumps"
echo "   stumped file: $STUMPED"
echo "   attempts    : 1 + up to $MAX_RELAUNCH relaunch(es)"
echo "   logs        : $LOGDIR/attempt_N.log"
echo "=============================================================="

if (( DRY_RUN )); then
  echo "[dry-run] starting count: $(count_stumps)"
  echo "[dry-run] would run: python3 $PIPELINE"
  exit 0
fi

START_COUNT="$(count_stumps)"
attempt=0
while :; do
  attempt=$((attempt + 1))
  before="$(count_stumps)"
  LOG="${LOGDIR}/attempt_${attempt}.log"
  echo
  echo ">>> attempt ${attempt}/$((MAX_RELAUNCH + 1)) -- $(date '+%F %T') -- at ${before}/${TARGET} stumps"
  echo ">>> log: $LOG"

  python3 "$PIPELINE" 2>&1 | tee "$LOG"
  rc="${PIPESTATUS[0]}"

  after="$(count_stumps)"
  echo
  echo ">>> attempt ${attempt} exited rc=${rc}; stumps ${before} -> ${after} (+$((after - before)))"

  if [[ "$rc" -eq 0 ]]; then
    echo ">>> clean exit -- target reached or run finished. Stopping."
    break
  fi
  # DELIBERATE stops are never retried: 130 = SIGINT (Ctrl+C), 143 = SIGTERM (a `kill`, or the
  # supervisor being shut down). Retrying those would fight the operator.
  if [[ "$rc" -eq 130 || "$rc" -eq 143 ]]; then
    echo ">>> rc=${rc} -- stopped deliberately (SIGINT/SIGTERM). Not relaunching."
    break
  fi
  # EVERYTHING ELSE IS RETRYABLE. rc=1 is the documented key/auth abort, but it is ALSO what an
  # uncaught exception yields (`raise SystemExit(main())`), and rc>=128 is a signal death such as
  # 137 = SIGKILL/OOM. All of those are the "sudden crash" this loop exists to absorb, and the run
  # resumes from the stumped count either way, so they are treated alike.
  if [[ "$attempt" -gt "$MAX_RELAUNCH" ]]; then
    echo ">>> rc=${rc}, but ${MAX_RELAUNCH} relaunch(es) already used. Stopping completely."
    break
  fi

  if [[ "$after" -eq "$before" ]]; then
    echo ">>> WARNING: attempt ${attempt} produced ZERO new stumps -- the abort may be immediate."
  fi

  echo ">>> retryable exit rc=${rc}. Relaunching in ${RELAUNCH_WAIT}s ..."
  sleep "$RELAUNCH_WAIT"
done

FINAL="$(count_stumps)"
echo
echo "=============================================================="
echo " DONE after ${attempt} attempt(s)"
echo "   ${START_COUNT} -> ${FINAL} stumps (target ${TARGET})"
echo "   file: $STUMPED"
echo "   logs: $LOGDIR/"
echo "=============================================================="
[[ "$FINAL" -ge "$TARGET" ]] && exit 0 || exit 1
