#!/bin/sh
# Quét các file đã staged để tìm secret phổ biến. Thoát mã 1 nếu phát hiện.
PATTERN='(sk-ant-[A-Za-z0-9_-]{10,}|sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{20,}|xox[baprs]-[A-Za-z0-9-]{10,}|-----BEGIN [A-Z ]*PRIVATE KEY-----|(api[_-]?key|secret|password|token)[[:space:]]*[=:][[:space:]]*["'"'"']?[A-Za-z0-9_\-]{16,})'
FILES=$(git diff --cached --name-only --diff-filter=ACM | grep -v -e '^scripts/check_secrets.sh$' -e '^\.env\.example$')
[ -z "$FILES" ] && exit 0
if echo "$FILES" | xargs grep -nIE "$PATTERN" 2>/dev/null; then
  echo "❌ Phát hiện nghi ngờ secret trong file staged. Commit bị chặn." >&2
  exit 1
fi
if git diff --cached --name-only | grep -E '(^|/)\.env($|\.)' | grep -v '\.env\.example$'; then
  echo "❌ Không được commit file .env" >&2
  exit 1
fi
exit 0
