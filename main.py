import os

docs = [
    {"id": 1, "title": "等价类划分", "text": "x在[1,100]整数：1个有效等价类，2个无效等价类；年龄7~17、18~59、60~80：3个有效，2个无效。"},
    {"id": 2, "title": "边界值分析", "text": "x在[10,50]，重点测9、10、50、51。"},
    {"id": 3, "title": "黑盒白盒", "text": "黑盒不看源代码，依据需求规格说明书；白盒检查程序内部结构和逻辑路径。"},
    {"id": 4, "title": "语句分支覆盖", "text": "语句覆盖：每个语句至少执行一次，覆盖所有节点，最弱；分支覆盖：每个判定真假各一次，覆盖所有有向边。"},
    {"id": 5, "title": "桩模块驱动模块", "text": "桩模块模拟被测模块调用的下层子模块；驱动模块模拟调用被测模块的上层。"},
    {"id": 6, "title": "集成测试", "text": "集成测试关注模块间接口、数据传递、组合后功能；不验证单个模块内部逻辑。"},
]

def retrieve(question, docs, top_n=2):
    scored = []
    for d in docs:
        score = sum(1 for c in question if c in d["title"] + d["text"])
        scored.append((score, d))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [d for _, d in scored[:top_n]]

def build_prompt(question, chunks, history):
    text = "\n".join(f"{i+1}. {c['title']}：{c['text']}" for i, c in enumerate(chunks))
    hist = "\n".join(history)
    return f"已知资料：\n{text}\n对话记录：\n{hist}\n问题：{question}\n请只根据以上资料回答，如果资料里没有，就说不知道。"

def ask(prompt):
    import requests
    API_KEY = os.environ.get("GROQ_API_KEY", "你的key填在这里")
    if API_KEY == "你的key填在这里":
        return "先把 API_KEY 换成你自己的 Groq key 再问。"
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}
    data = {"model": "openai/gpt-oss-120b", "messages": [{"role": "user", "content": prompt}]}
    r = requests.post(url, headers=headers, json=data)
    if r.status_code != 200:
        return f"请求没成功，状态码：{r.status_code}"
    return r.json()["choices"][0]["message"]["content"]

history = []
if os.path.exists("chat_history.txt"):
    with open("chat_history.txt", "r", encoding="utf-8") as f:
        history = [line.strip() for line in f if line.strip()]

while True:
    q = input("你问：")
    if q == "退出":
        break
    prompt = build_prompt(q, retrieve(q, docs), history)
    answer = ask(prompt)
    print("助手：", answer)
    history.append("用户：" + q)
    history.append("助手：" + answer)
    with open("chat_history.txt", "a", encoding="utf-8") as f:
        f.write("用户：" + q + "\n")
        f.write("助手：" + answer + "\n")
