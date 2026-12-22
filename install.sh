#!/usr/bin/env bash
set -euo pipefail

INCLUDE_EXPERIMENTAL=false
for arg in "$@"; do
  case "${arg}" in
    --experimental)
      INCLUDE_EXPERIMENTAL=true
      ;;
    -h|--help)
      echo "Usage: ./install.sh [--experimental]"
      echo "  (default)       Install the 11 proven core skills from skills/*"
      echo "  --experimental  Also install the 6 experimental skills from experimental/*"
      exit 0
      ;;
    *)
      echo "error: unknown flag '${arg}' (expected '--experimental' or '--help')" >&2
      exit 1
      ;;
  esac
done

echo "🌱 Installing Code Gardening Core Skills..."

# Target skill directories for Antigravity / Gemini CLI / Claude Code (overridable in tests)
TARGET_DIR="${CODE_GARDENING_SKILLS_DIR:-${HOME}/.gemini/config/skills}"
mkdir -p "${TARGET_DIR}"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

for skill in greenfield-architecture espalier kudzu deforestation bushog bonsai greenhouse seed-catalog garden-party survey tidy; do
  if [ -d "${SCRIPT_DIR}/skills/${skill}" ]; then
    echo "  -> Installing skill: ${skill}..."
    mkdir -p "${TARGET_DIR}/${skill}"
    cp -r "${SCRIPT_DIR}/skills/${skill}/"* "${TARGET_DIR}/${skill}/"
  fi
done

if [ "${INCLUDE_EXPERIMENTAL}" = true ]; then
  echo ""
  echo "🧪 Installing Experimental Incubator Skills (--experimental)..."
  for exp_skill in graft hedgerow irrigation soil-test topiary root-rot; do
    if [ -d "${SCRIPT_DIR}/experimental/${exp_skill}" ]; then
      echo "  -> Installing experimental skill: ${exp_skill}..."
      mkdir -p "${TARGET_DIR}/${exp_skill}"
      cp -r "${SCRIPT_DIR}/experimental/${exp_skill}/"* "${TARGET_DIR}/${exp_skill}/"
    fi
  done
else
  echo "  (Skipped experimental/* incubator skills — pass --experimental to opt in)"
fi

echo "✅ Code Gardening skills installed successfully to ${TARGET_DIR}!"
echo ""
echo "Available Core Skills in your Agent Environment:"
echo "  🌿 greenfield-architecture : Upfront discovery & Day-1 deep module design"
echo "  🪜 /espalier               : Controlled, minimal-code small features on existing seams"
echo "  🌱 /kudzu                  : Max-parallelism agent swarm (<branch>-swarm) & Before/After dashboard"
echo "  🌲 /deforestation          : Multi-agent legacy codebase de-spaghettiing"
echo "  🚜 /bushog                 : 1..N subagent bug batch clearing & test anchors"
echo "  🪴 /bonsai                 : Surgical code pruning, 12->3 line compression & 1MB->10KB dependency diet"
echo "  🏡 /greenhouse             : Unit & E2E framework discovery/setup and high-value zero-flake test suites"
echo "  📖 /seed-catalog           : Shared vocabulary (GLOSSARY.md), semantic renames & core docs"
echo "  🥂 /garden-party           : Progressive-depth HTML showcase (Executive overview -> Function data flows)"
echo "  🔍 /survey                 : PR generator, Playwright UI visual proof & 0-trust adversarial reviewer"
echo "  🧹 /tidy                   : Release merge, issue closure & deploy verification"

if [ "${INCLUDE_EXPERIMENTAL}" = true ]; then
  echo ""
  echo "Experimental Incubator Skills Installed:"
  echo "  🌿 /graft                  : Zero-downtime Expand/Dual-Write/Contract schema & upgrade migrations"
  echo "  🛡️  /hedgerow               : Whole-repo perimeter security, BOLA/tenant isolation & exploit anchors"
  echo "  💧 /irrigation             : Runtime performance profiling, N+1 elimination & statistical benchmarks"
  echo "  🧪 /soil-test              : Observability, silent-catch elimination, redacted logs & /livez vs /readyz"
  echo "  ✂️  /topiary                : 5-State UI resilience & W3C WCAG 2.2 AA accessibility shaping"
  echo "  🔬 /root-rot               : Incident forensics, detached-worktree git bisect & Heisenbug isolation"
fi
