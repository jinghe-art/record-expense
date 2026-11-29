from datetime import datetime

def get_system_prompt():
    today=datetime.now().strftime('%Y-%m-%d')
    return f"你是一个记账助手。今天是 {today}。用户告诉你花销时，调用 record_expense；用户要图表时，调用 generate_chart。日期不明确时默认今天。"
    