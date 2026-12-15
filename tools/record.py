from storage.sqlite_store import e_load,e_save
from datetime import datetime
from typing import Optional

#记录花销,note为备注
def record_expense(amount:float,category:str,date:Optional[str]=None,note:str=''):
    if date is None:
        date=datetime.now().strftime('%Y-%m-%d')
    records=e_load()  #读取账本

    #追加花销
    records.append({     
        'amount':amount,
        'category':category,
        'date':date,
        'note':note
    })
    e_save(records)   #保存

    return f'已记录:{date} {category} {amount}元'


#删，能够删除错误账单
def del_expense(index:Optional[int]=None,date:Optional[str]=None,category:Optional[str]=None,amount:Optional[float]=None):
    '''
   删除一笔花销
   优先按照index删（用户说：删第一笔）
   否则按条件（日期+类别+金额）匹配删除。
    '''
    records=e_load()
    if not records:
        return '账本为空，无可删记录'
    
    #按序号删
    if index is not None:
        if 0<=index<=len(records):
            removed=records.pop(index)
            e_save(records)
            return f'已删除第{index+1}笔:{removed}'
        return '序号不存在，请重新确认'
    
    #按条件删
    if not (date and category and amount):
        return "请提供要删除的信息（日期+类别+金额），或告诉我第几笔"
    
    for i,r in enumerate(records):
        if r['date']==date and r['category']==category and r['amount']==amount:
            removed=records.pop(i)
            e_save(records)
            return f"已删除{removed}"
        return  '未找到匹配的记录'

#查，查看消费
def list_expenses(limit:int=5):
    '''列出最近几笔花销，方便用户确认要修改、删除哪笔。'''
    records=e_load()
    if not records:
        return '账本为空'
    recent=records[-limit:]
    lines=[ ]
    for i,r in enumerate(recent,start=len(records)-limit+1):
        lines.append(f"第{i}笔:{r['date']} {r['category']} {r['amount']}元 {r.get('note',' ')}")
    return '\n'.join(lines)

#改，修改金额
def update_expense(index:int,amount:Optional[float]=None,category:Optional[str]=None,note:Optional[str]=None):
    '''修改一笔已有花销，index从记录序号开始（从1开始）'''
    records=e_load()
    if not records:
        return '账本为空'
    
    idx=index-1  #用户说的第一笔对应索引列表的0
    if not(0<=index<=len(records)):
        return '序号不存在'
    
    if amount is not None:
        records[idx]['amount']=amount
    if category is not None:
        records[idx]['category']=category
    if note is not None:
        records[idx]['note']=note
    
    e_save(records)
    return f'已更新为{records[idx]}'
