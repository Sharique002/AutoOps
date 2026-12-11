#!/usr/bin/env bash
# ==============================================================================
# AutoOps — Repository Hygiene & Secret Leak Detection
# ==============================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"

echo "=== AutoOps: Secret Scanning & Repository Hygiene Check ==="
echo "Scanning tracked git files in: ${REPO_DIR}"

cd "${REPO_DIR}"

VIOLATIONS=0

# 1. Verify sensitive files are not tracked by Git
FORBIDDEN_FILES=(
  ".env"
  ".env.local"
  ".env.production"
  "nagios/.env"
  "terraform/terraform.tfvars"
  "id_rsa"
  "*.pem"
  "*.key"
  "*.p12"
)

for pattern in "${FORBIDDEN_FILES[@]}"; do
  # shellcheck disable=SC2086
  MATCHES=$(git ls-files "${pattern}" 2>/dev/null || true)
  if [[ -n "${MATCHES}" ]]; then
    echo "ERROR: Forbidden sensitive file tracked in git: ${MATCHES}"
    VIOLATIONS=$((VIOLATIONS + 1))
  fi
done

# 2. Verify no known/rotated test credentials exist in tracked files
EXCLUDE_SPECS=(
  ":!scripts/check_secrets.sh"
  ":!tests/test_ci_workflow.py"
  ":!tests/test_hygiene_and_docs.py"
)

RETIRED_LITERALS=(
  "AutoOpsPass"
  "AutoOps_Rotated"
)

for lit in "${RETIRED_LITERALS[@]}"; do
  if git grep -qi "${lit}" -- "${EXCLUDE_SPECS[@]}"; then
    echo "ERROR: Found retired credential reference '${lit}' in tracked files:"
    git grep -n -i "${lit}" -- "${EXCLUDE_SPECS[@]}" | cut -d: -f1,2
    VIOLATIONS=$((VIOLATIONS + 1))
  fi
done

# 3. Check for typical credential, private key, and URI-embedded secret patterns
PATTERNS=(
  "BEGIN.*PRIVATE KEY"
  "AKIA[0-9A-Z]{16}"
  "gh[pousr]_[0-9a-zA-Z]{36}"
  "github_pat_[0-9a-zA-Z_]{20,}"
  "xox[baprs]-[0-9a-zA-Z]{10,48}"
)

for pattern in "${PATTERNS[@]}"; do
  if git grep -E -q -i "${pattern}" -- "${EXCLUDE_SPECS[@]}"; then
    echo "ERROR: Tracked file matches suspicious credential pattern '${pattern}':"
    git grep -E -n -i "${pattern}" -- "${EXCLUDE_SPECS[@]}" | cut -d: -f1,2
    VIOLATIONS=$((VIOLATIONS + 1))
  fi
done

if [[ ${VIOLATIONS} -gt 0 ]]; then
  echo ""
  echo "FAIL: Repository hygiene check detected ${VIOLATIONS} credential/hygiene violation(s)."
  exit 1
fi

echo "Repository hygiene check: PASSED (Zero tracked secrets or credentials detected)"
echo "=== Secret Scanning Complete ==="
