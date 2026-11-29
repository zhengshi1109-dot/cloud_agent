# Cloud Agent Workbench
> 轻量化本地AI Agent工作台，Web界面 + 文件读写能力，可直接在会话内上传文本文件，交给大模型分析、生成代码、输出文档。
>
> 原先设计对接 Claude Code，因模型接口为 OpenAI 兼容格式，改为使用 Aider 作为Agent执行引擎。

## 项目结构
```
cloud-agent-workbench/
├── docker-compose.yml
├── Dockerfile
├── .env.example          # 环境变量模板，不要填入真实密钥
├── .gitignore
├── README.md
├── backend/
│   ├── main.py           # FastAPI 主服务
│   ├── database.py       # SQLite 会话与消息数据模型
│   ├── agent_runner.py   # 封装Aider调用，捕获流式输出
│   ├── file_api.py       # 文件上传、浏览、下载接口
│   ├── schemas.py
│   └── requirements.txt
└── frontend/
    ├── index.html
    ├── app.js            # 原生 Vanilla JS，无前端框架、无需打包，快速部署
    └── style.css
```

## 模型信息
- 模型名称：`openai/linext-5.3-luna`
- API Base URL：`https://xxxxx.up.railway.app/api/model/v1`
- 临时 API Key：`exam_T89etuvSxxxxxxxxxxxxxxxxxxxxxxxx`

> ⚠️ 注意：该密钥为临时测试凭证，请勿对外公开、长期用于生产；兼容适配由使用者自行处理。

## 快速启动
```bash
# 进入 backend 目录
cd ~/workspace_zs/ai_agent/cloud-agent-workbench/backend

# 创建python虚拟环境
conda create -n agent-bench python=3.11 -y

# 安装python依赖
pip install -r requirements.txt

# 安装 Aider（命令行AI Agent）
pip install aider-chat

# 配置环境变量（当前shell生效）
export AGENT_API_KEY="exam_T89etuvSxxxxxxxxxxxxxxxxxxxxxxxx"
export AGENT_BASE_URL="https://xxxxx.up.railway.app/api/model/v1"
export AGENT_MODEL_NAME="openai/linext-5.3-luna"

# 启动服务
uvicorn main:app --host 0.0.0.0 --port 8080
```

## 功能特性
- ✅ 多会话管理，会话隔离工作目录
- ✅ Web聊天界面：用户输入在右侧，Agent回复在左侧
- ✅ 支持上传文本类文件（`.txt`/`.py`/`.md`/`.json`/`.csv`等），选中文件后连同prompt一起交给模型分析
- ✅ 流式输出日志，实时查看Agent执行过程
- ✅ 文件下载，直接获取Agent生成的产物
- ✅ 轻量架构：后端FastAPI + 原生前端，无复杂构建流程

## 使用说明
1. 打开浏览器访问 `http://localhost:8080`
2. 新建会话
3. 上传文本文件，在会话文件列表点击文件名选中待分析文件
4. 在输入框发送指令（例如：`帮我总结这个文件`）
5. Agent读取文件内容并执行任务，结果展示在聊天面板
