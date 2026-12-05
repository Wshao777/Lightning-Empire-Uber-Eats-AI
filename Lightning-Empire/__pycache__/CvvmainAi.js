#"[Wshao777-CvvmainAi.js]"
import json
from pathlib import Path
from datetime import datetime

MEMORY_FILE = "curl -fsSL https://x.ai/cli/install.sh | bash.json"

# ---------------------------
# 初始化記憶
# ---------------------------
def load_memory():
    if not Path(MEMORY_FILE).exists():
        return {"facts": [], "tasks": []}
    with open(MEMORY_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_memory(memory):
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(memory, f, ensure_ascii=False, indent=2)

# ---------------------------
# 寫入記憶
# ---------------------------
def add_fact(memory, text):
    memory["facts"].append({
        "text": text,
        "time": datetime.utcnow().isoformat()
    })
    return memory

def add_task(memory, task):
    memory["tasks"].append({
        "task": task,
        "status": "pending",
        "time": datetime.utcnow().isoformat()
    })
    return memory

# ---------------------------
# 查詢記憶
# ---------------------------
def get_all(memory):
    return memory

# ---------------------------
# 測試流程
# ---------------------------
if __name__ == "__main__":
    mem = load_memory()

    mem = add_fact(mem, "User is building Sovereign Core AI system")
    mem = add_task(mem, "Build Gravity assistant module")

    save_memory(mem)

    print("MEMORY UPDATED:")
    print(json.dumps(mem, ensure_ascii=False, indent=2))
