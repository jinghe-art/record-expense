import json,os
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FILE = os.path.join(BASE_DIR,'data', "expenses.json")

#------记账功能------
#读取账本
def e_load():
    if not os.path.exists(DATA_FILE):
        return []
    with open (DATA_FILE,'r',encoding='utf-8') as f:
        return json.load(f)
    
#写入，增
def e_save(records):
    with open (DATA_FILE,'w',encoding='utf-8') as f:
        #json.dump(...)：把 Python 数据写成 JSON 文件;ensure_ascii=False：让中文正常显示;indent=2：格式化，看起来整齐
        json.dump(records,f,ensure_ascii=False,indent=2)
