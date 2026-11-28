import json
import os
from datetime import datetime
from dotenv import load_dotenv   #读取.env文件加载密钥
from openai import OpenAI

from tools.record import record_expense, del_expense,list_expenses,update_expense
from tools.chart import gen_chart
from agent.schemas import tools_schema

load_dotenv()
client=OpenAI(
    api_key=os.getenv('OPENAI_API_KEY'),
    base_url=os.getenv('OPENAI_BASE_URL')
)


# 把工具名字映射到真实python函数
available_functions={
    'record_expense':record_expense,
    'gen_chart':gen_chart,
    'del_expense':del_expense,
    'list_expenses':list_expenses,
    'update_expense':update_expense
}

#整个 Agent 的大脑
def run_agent(user_input:str,history:list):
    history.append({'role':'user','content':user_input})  #把用户的话加入历史

    #第一次请求，让模型思考
    response=client.chat.completions.create(
        model='glm-4.5',
        messages=history,
        tools=tools_schema,  # type: ignore
    )

    #保存模型回复
    msg=response.choices[0].message
    history.append(msg)
    if msg.tool_calls:   #检查模型是否伸手工具
        for tool_call in msg.tool_calls:   #需要改成兼容字符串和文件的形式，后续跑通架构再来修改
            fn_name=tool_call.function.name # type: ignore
            fn_args=json.loads(tool_call.function.arguments) # type: ignore
            result=available_functions[fn_name](**fn_args)
            
            #把工具结果塞回模型
            history.append({
                'role':'tool',
                'tool_call_id':tool_call.id,
                'content':str(result)
            })

        #第二次请求，让模型回答,生成最终回复
        second_response=client.chat.completions.create(
            model='glm-4.5',
            messages=history,
        )
        final=second_response.choices[0].message
        history.append(final)
        return final.content
    else:
        return msg.content
    

if __name__=='__main__':
    today=datetime.now().strftime('%Y-%m-%d')
    system_prompt = f"你是一个记账助手。今天是 {today}。用户告诉你花销时，调用 record_expense；用户要图表时，调用 generate_chart。日期不明确时默认今天。"
    
    history=[{'role':'system','content':system_prompt}]

    print("记账小助手已启动！输入'q'结束")
    while True:
        user=input('\n你：')
        if user=='q':
            break

        reply=run_agent(user,history)
        print(f'小助手：{reply}')
