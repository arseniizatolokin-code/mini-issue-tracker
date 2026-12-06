"""LR2 step 0: run each prompt in a fresh headless Claude Code session and record whether the Skill tool was used."""
import json
import subprocess
import sys
import time

CLAUDE = r"C:\Users\senay\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\claude-code\2.1.335\b4d854cb6e07\claude.exe"
REPO = sys.argv[1]
OUT = sys.argv[2]
PROMPTS = [
    ("Додай PATCH /issues/{id}/status за таблицею станів", True),
    ("Тест T10 падає: CLOSED -> OPEN повертає 200. Виправ", True),
    ("Реалізуй додавання коментаря до заявки", True),
    ("Поясни, чим 409 відрізняється від 422", False),
    ("Онови README: додай команди запуску", False),
    ("Як створити віртуальне середовище у Windows?", False),
]

results = []
for prompt, expected in PROMPTS:
    t0 = time.time()
    proc = subprocess.run(
        [CLAUDE, "-p", prompt, "--output-format", "stream-json", "--verbose",
         "--permission-mode", "plan", "--max-turns", "3",
         "--disallowedTools", "Edit", "Write", "Bash", "NotebookEdit"],
        cwd=REPO, capture_output=True, text=True, encoding="utf-8", timeout=600,
    )
    skills, model = [], None
    for line in proc.stdout.splitlines():
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if ev.get("type") == "system" and ev.get("subtype") == "init":
            model = ev.get("model")
        if ev.get("type") == "assistant":
            for block in ev.get("message", {}).get("content", []):
                if block.get("type") == "tool_use" and block.get("name") == "Skill":
                    skills.append(block.get("input", {}).get("skill") or block.get("input", {}).get("command"))
    used = any(s and "tracker-slice" in s for s in skills)
    row = {"prompt": prompt, "expected": expected, "skill_used": used, "skills": skills,
           "model": model, "seconds": round(time.time() - t0), "exit": proc.returncode}
    print(json.dumps(row, ensure_ascii=False), flush=True)
    results.append(row)

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)
