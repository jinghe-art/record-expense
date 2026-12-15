import json
import os
from storage.sqlite_store import init_db, e_save

# 1. 定位旧数据文件
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
JSON_FILE = os.path.join(BASE_DIR, "data", "expenses.json")

def migrate():
    if not os.path.exists(JSON_FILE):
        print("找不到旧数据文件 data/expenses.json，跳过迁移。")
        return

    # 2. 读取旧 JSON
    with open(JSON_FILE, "r", encoding="utf-8") as f:
        old_records = json.load(f)

    if not old_records:
        print("旧数据为空，无需迁移。")
        return

    print(f"发现 {len(old_records)} 条旧数据，开始写入 SQLite...")

    # 3. 初始化数据库（建表）
    init_db()

    # 4. 调用你写好的 _save 函数，把旧数据写进数据库
    # 注意：为了保证干净，我们可以先把数据库清空（可选）
    e_save(old_records) 
    
    print(f"🎉 迁移成功！{len(old_records)} 条数据已进入 data/expenses.db")

if __name__ == "__main__":
    migrate()