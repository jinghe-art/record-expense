from agent.core import run_agent
from agent.prompts import get_system_prompt

if __name__=='__main__':
    
    #获取提示词
    system_prompt=get_system_prompt()

    history=[{'role':'system','content':system_prompt}]

    print("记账小助手已启动！输入'q'结束")
    while True:
        user=input('\n你：')
        if user=='q':
            break

        reply=run_agent(user,history)
        print(f'小助手：{reply}')
