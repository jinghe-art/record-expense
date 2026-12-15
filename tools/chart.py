import matplotlib
matplotlib.use('Agg')

import matplotlib.pyplot as plt
import pandas as pd
import os
from storage.sqlite_store import e_save, e_load

plt.rcParams['font.sans-serif']=['Arial Unicode MS']  #macOS  
plt.rcParams['axes.unicode_minus']=False
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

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
        wedges,texts,autotexts=ax.pie( # type: ignore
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
    # 把路径指向 data/charts 下
    chart_dir = os.path.join(BASE_DIR, "data", "charts")

# 建议加上这一行，防止文件夹不存在时报错
    os.makedirs(chart_dir, exist_ok=True)

    # 拼接完整的图片路径
    path = os.path.join(chart_dir, f"chart_{start_date}_{end_date}.png")
    plt.savefig(path)
    plt.close()
    return f"图表已保存：{path}"