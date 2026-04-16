#!/usr/bin/env bash
# PostToolUse hook — Edit | Write
# backend/requirements.txt 가 수정되면 PRD 문서를 자동 업데이트합니다.

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON="$REPO_ROOT/venv/Scripts/python"

# stdin 에서 훅 페이로드 읽기
PAYLOAD=$(cat)

# tool_input.file_path 추출 (-c 방식으로 here-doc 충돌 회피)
FILE_PATH=$(printf '%s' "$PAYLOAD" | "$PYTHON" -c "
import sys, json
try:
    d = json.load(sys.stdin)
    print(d.get('tool_input', {}).get('file_path', ''))
except Exception:
    print('')
")

# requirements.txt 변경 시에만 실행
if [[ "$FILE_PATH" == *"requirements.txt"* ]]; then
    echo "[Hook] requirements.txt 변경 감지 → PRD 버전 자동 업데이트 중..."
    "$PYTHON" "$REPO_ROOT/scripts/update_prd_versions.py"
fi
