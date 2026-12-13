#!/bin/sh
# Cài pre-commit hook chạy scripts/check_secrets.sh
set -e
ROOT=$(git rev-parse --show-toplevel)
cat > "$ROOT/.git/hooks/pre-commit" <<'HOOK'
#!/bin/sh
exec sh "$(git rev-parse --show-toplevel)/scripts/check_secrets.sh"
HOOK
chmod +x "$ROOT/.git/hooks/pre-commit"
echo "Đã cài pre-commit hook."
