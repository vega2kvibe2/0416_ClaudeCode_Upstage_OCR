#!/usr/bin/env python3
"""
backend/requirements.txt 의 패키지 버전을 읽어서 PRD 문서에 자동 반영합니다.

업데이트 대상:
  1. 섹션 11 기술 스택 표 (LangChain, LangChain-Core, LangChain-Upstage 버전)
  2. Phase 1 requirements.txt 코드 블록
"""

import re
import os
import sys

# Windows 터미널 cp949 인코딩 문제 방지
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if sys.stderr.encoding and sys.stderr.encoding.lower() != "utf-8":
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REQUIREMENTS_FILE = os.path.join(REPO_ROOT, "backend", "requirements.txt")
PRD_FILE = os.path.join(REPO_ROOT, "PRD_영수증_지출관리앱.md")

# PRD 기술 스택 표에서 업데이트할 패키지 매핑
# { requirements 패키지명: PRD 표의 기술명 }
TECH_TABLE_MAP = {
    "langchain":         "LangChain",
    "langchain-core":    "LangChain-Core",
    "langchain-upstage": "LangChain-Upstage",
}


def parse_requirements(req_file: str) -> dict:
    """requirements.txt 에서 { 패키지명(소문자): (연산자, 버전) } 파싱"""
    versions = {}
    with open(req_file, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            # "langchain==1.2.15"  /  "pillow>=11.0.0"  /  "uvicorn[standard]==0.29.0"
            match = re.match(r"^([A-Za-z0-9_\-]+)(\[.*?\])?([=><]+)(.+)$", line)
            if match:
                pkg = match.group(1).lower()
                op  = match.group(3)
                ver = match.group(4).strip()
                versions[pkg] = (op, ver)
    return versions


def update_tech_table(content: str, versions: dict) -> str:
    """섹션 11 기술 스택 표의 버전 셀을 업데이트"""
    for pkg, display in TECH_TABLE_MAP.items():
        if pkg not in versions:
            continue
        op, ver = versions[pkg]
        # 예: | LangChain | v1.2.15 |  →  | LangChain | v1.2.15 |
        pattern = rf"(\|\s*{re.escape(display)}\s*\|\s*)v[\d\.]+"
        replacement = rf"\g<1>v{ver}"
        new_content = re.sub(pattern, replacement, content)
        if new_content != content:
            content = new_content
    return content


def update_requirements_block(content: str, req_file: str) -> str:
    """Phase 1 requirements.txt 코드 블록을 현재 파일 내용으로 교체"""
    with open(req_file, "r", encoding="utf-8") as f:
        req_text = f.read().rstrip()

    # #### requirements.txt\n```txt\n...\n``` 블록을 교체
    pattern = r"(#### requirements\.txt\s*\n```txt\s*\n)(.*?)(```)"
    replacement = rf"\g<1>{req_text}\n\g<3>"
    new_content = re.sub(pattern, replacement, content, flags=re.DOTALL)
    return new_content


def main():
    if not os.path.exists(REQUIREMENTS_FILE):
        print(f"[SKIP] requirements.txt not found: {REQUIREMENTS_FILE}", file=sys.stderr)
        sys.exit(0)
    if not os.path.exists(PRD_FILE):
        print(f"[SKIP] PRD file not found: {PRD_FILE}", file=sys.stderr)
        sys.exit(0)

    with open(PRD_FILE, "r", encoding="utf-8") as f:
        content = f.read()

    versions = parse_requirements(REQUIREMENTS_FILE)
    updated = update_tech_table(content, versions)
    updated = update_requirements_block(updated, REQUIREMENTS_FILE)

    if updated == content:
        print("[PRD] 변경 사항 없음 - 업데이트 스킵")
        sys.exit(0)

    with open(PRD_FILE, "w", encoding="utf-8") as f:
        f.write(updated)

    changed_pkgs = [
        f"{TECH_TABLE_MAP[p]}={v}" for p, (_, v) in versions.items()
        if p in TECH_TABLE_MAP
    ]
    print(f"[PRD 업데이트 완료] {', '.join(changed_pkgs)}")


if __name__ == "__main__":
    main()
