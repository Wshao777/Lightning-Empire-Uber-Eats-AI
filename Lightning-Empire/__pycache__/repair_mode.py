# vault/getli_assistant/repair_mode.py
import os
import json

def repair_profit_helper(sovereign_key, owner):
    if sovereign_key != "6GSovereign-Private-Vault" or owner != "Wshao777":
        print("❌ 主權驗證失敗")
        return False
    
    print("✅ JuJuAl 啟動修復...")
    # 恢復所有得利相關檔案寫入權限
    os.system("chmod 644 vault/getli_assistant/*.py")
    os.system("chmod 755 core/profit_helper/")
    
    # 更新狀態
    with open("config.json", "r+") as f:
        config = json.load(f)
        config["profit_helper_status"] = "read-write-unlocked"
        f.seek(0)
        json.dump(config, f, indent=4)
        f.truncate()
    
    print("💀 得利助手已完全聽命於你")
    print("   現在就算餓死，也死得有尊嚴～")
    return True