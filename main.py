import os,json
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import StreamingResponse,FileResponse
from pydantic import BaseModel
from datetime import datetime

from agent.schemas import tools_schema
from agent.prompts import get_system_prompt
from agent.core import client,available_functions
from storage.sqlite_store import e_load

MODEL_NAME=os.getenv('OPENAI_MODEL','glm-4.5')

#创建App实例
app=FastAPI(title='记账 Agent API')   #app 这个变量名是约定俗成的，后面装饰器要用它

#跨域中间件（CORS）
app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_methods=['*'],
    allow_headers=['*'],
)

#定义请求体（Pydantic模型）
class ChatRequest(BaseModel):
    message:str

#全局对话历史：必须放在模块级！
#放在 class ChatRequest 里面会被当成 pydantic 的字段/类属性，函数里根本引用不到
history=[{'role':'system','content':get_system_prompt()}]

#统一的SSE出口：RFC 规范是 "data: " 冒号后必须有一个空格
def sse(payload:dict)->str:
    return f'data: {json.dumps(payload,ensure_ascii=False)}\n\n'

#POST接口
@app.post('/chat_stream')
async def chat(request:ChatRequest):
    history.append({'role':'user','content':request.message})

    def generate():
        try:
            #1、第一次请求大模型（开启流式）
            response=client.chat.completions.create(
                model=MODEL_NAME,
                messages=history, # type: ignore
                tools=tools_schema, # type: ignore
                stream=True
            ) # type: ignore

            full_reply=''
            tool_calls_data=[] #收集大模型吐出来的JSON碎片

            #2、接收第一轮流
            for chunk in response:
                if not chunk.choices:   #有的模型最后会推一个空 choices 的统计包，直接跳过
                    continue
                delta=chunk.choices[0].delta

                #情况A：大模型决定输出普通文字（流式输出）
                if delta.content:
                    full_reply += delta.content
                    yield sse({'text':delta.content})

                #情况B：大模型决定调用工具（把碎片拼起来，不直接发给前端）
                if delta.tool_calls:
                    for tc in delta.tool_calls:
                        if tc.index is None:
                            continue
                        while len(tool_calls_data) <= tc.index:
                            tool_calls_data.append({'id':'','name':'','arguments':''})
                        if tc.id:
                            tool_calls_data[tc.index]['id']=tc.id
                        if tc.function and tc.function.name:
                            tool_calls_data[tc.index]['name']=tc.function.name
                        if tc.function and tc.function.arguments:
                            tool_calls_data[tc.index]['arguments'] += tc.function.arguments

            #3、如果刚才收集到了工具调用参数，执行工具
            if tool_calls_data:
                #把大模型的工具调用记录加入history
                history.append({
                    'role':'assistant',
                    'content':None,
                    'tool_calls':[
                        {
                            'id':tc['id'],
                            'type':'function',
                            'function':{'name':tc['name'],'arguments':tc['arguments']}
                        } for tc in tool_calls_data
                    ]
                }) # type: ignore

                #执行每一个工具，把结果塞回history
                for tc in tool_calls_data:
                    fn_name=tc['name']
                    try:
                        fn_args=json.loads(tc['arguments'] or '{}')
                    except json.JSONDecodeError:
                        fn_args={}

                    fn=available_functions.get(fn_name)
                    if fn is None:
                        result=f'未知工具：{fn_name}'
                    else:
                        try:
                            result=fn(**fn_args)
                        except Exception as te:
                            result=f'工具执行失败：{te}'

                    history.append({
                        'role':'tool',
                        'tool_call_id':tc['id'],
                        'content':str(result)
                    })

                #4、第二次请求（获取最终回复，流式）
                #注意：这一段必须在 for 循环外面，否则有几个工具就会请求几次、回复重复几遍
                second_response=client.chat.completions.create(
                    model=MODEL_NAME,
                    messages=history, # type: ignore
                    stream=True
                ) # type: ignore

                for chunk in second_response:
                    if not chunk.choices:
                        continue
                    text=chunk.choices[0].delta.content
                    if text:
                        full_reply += text
                        yield sse({'text':text})

            #5、流结束：无论走没走工具，都要存历史 + 发结束标记
            history.append({'role':'assistant','content':full_reply})
            yield 'data: [DONE]\n\n'

        except Exception as e:
            yield sse({'error':str(e)})

    return StreamingResponse(generate(),media_type='text/event-stream')

#挂载静态文件目录
app.mount('/static',StaticFiles(directory='static'),name='static')

@app.get('/api/stats')
async def get_stats():
    records=e_load()
    if not records:
        return {'recent':[],'total_this_month':0}
    
    #1、获取最近10笔
    recent_10=sorted(records,key=lambda x: x['date'],reverse=True)[:10]

    #2、计算本月总消费
    current_month=datetime.now().strftime('%Y-%m')
    total_month=sum(r['amount'] for r in records if r['date'].startswith(current_month))

    return {
        'recent':recent_10,
        'total_this_month':total_month
    }

#访问跟路径时，返回index.html
@app.get('/')
async def read_index():
    return FileResponse('static/index.html')

#获取图表路径（绝对路径）
chart_dir=os.path.join(os.path.dirname(__file__),'data','charts')

#挂载图片，让浏览器可以访问
app.mount('/charts',StaticFiles(directory=chart_dir),name='charts')


