import json,os
from datetime import datetime
import matplotlib.pyplot as plt
import pandas as pd

plt.rcParams['font.sans-serif']=['Arial Unicode MS']  #macOS  
plt.rcParams['axes.unicode_minus']=False

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "expenses.json")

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

#记录花销,note为备注
def record_expense(amount:float,category:str,date:str=None,note:str=''):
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
def del_expense(index:int=None,date:str=None,category:str=None,amount:float=None):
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
def update_expense(index:int,amount:float=None,category:str=None,note:str=None):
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


#-----图表功能------
#生成图表
def gen_chart(start_date:str,end_date:str,chart_type:str='pie'):
    records=e_load()
    df=pd.DataFrame(records)

    if df.empty:
        return '暂无数据'
    
    #按日期筛选
    df['date']=pd.to_datetime(df['date'])  #把 date 列转成真正的“日期时间”类型

    #标记哪些行在日期范围内
    mask=(df['date']>=start_date) & (df['date']<=end_date)
    df=df[mask]

    if df.empty:
        return '该时段无数据'
    
    #统计每个种类金额
    summary=df.groupby('category')['amount'].sum()

    #画图
    plt.figure(figsize=(8,5))

    #饼图or柱状图
    if chart_type=='pie':
        fig,ax=plt.subplots(figsize=(8,6))
        wedges,texts,autotexts=ax.pie(
            summary.values, # type: ignore
            labels=summary.index, # type: ignore
            autopct=lambda pct :f'{pct:.1f}%\n({pct/100*sum(summary.values):.0f}元)',
            startangle=90
        )
        ax.set_title(f'花销统计{start_date}-{end_date}')
        ax.axis('equal')
    else:
        summary.plot(kind='bar')
        plt.ylabel('金额（元）')

    plt.title(f'花销统计{start_date}至{end_date}')
    plt.tight_layout()

    #保存图片
    path = os.path.join(BASE_DIR, f"chart_{start_date}_{end_date}.png")
    plt.savefig(path)
    plt.close()
    return f"图表已保存：{path}"