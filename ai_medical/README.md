# 智能导诊AI Agent系统
> 徐州仁慈医院 · 软件工程师面试项目展示

## 项目亮点（面试重点介绍）

### 技术架构
```
用户对话
   │
   ▼
FastAPI 后端
   │
   ▼
Claude claude-sonnet-4-6 AI Agent（System Prompt + Tool Use）
   │
   ├──► recommend_department()   # 症状→科室推荐
   ├──► get_department_info()    # 科室信息查询
   ├──► book_appointment()       # 预约挂号
   ├──► check_queue_status()     # 候诊查询
   └──► get_exam_preparation()   # 检查须知
   │
   ▼
结构化结果 → 自然语言回复 → 前端展示
```

### 核心 AI Agent 能力
| 能力 | 实现方式 |
|------|----------|
| 多轮对话记忆 | 维护 conversation_history，每轮携带完整上下文 |
| 工具调用 (Tool Use) | Anthropic Function Calling，5个业务工具 |
| Agentic Loop | 模型自主决策何时调用工具、调用哪个工具 |
| 意图理解 | 通过 System Prompt 引导，自动识别挂号/查询/检查等意图 |
| 急症识别 | 关键词检测，优先路由至急诊 |

## 快速启动

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 配置 API Key
```bash
cp .env.example .env
# 编辑 .env，填入 ANTHROPIC_API_KEY
```

### 3a. Web界面模式（推荐展示）
```bash
python run.py
# 浏览器访问 http://localhost:8000
```

### 3b. 命令行模式（备用）
```bash
python demo_cli.py
# 输入 demo 运行完整演示场景
```

## 面试演示脚本

**演示路径1：症状导诊 + 科室查询**
1. 输入："我最近头痛、头晕，有时候手麻"
2. → Agent调用 `recommend_department` 推荐神经科
3. 输入："神经科在哪里？候诊情况怎么样？"
4. → Agent调用 `get_department_info` + `check_queue_status`

**演示路径2：完整预约挂号流程**
1. 输入："我想预约神经科刘伟主任"
2. → Agent引导填写患者信息（多轮对话）
3. → 确认后调用 `book_appointment`，返回预约号

**演示路径3：检查须知**
1. 输入："医生让我做CT，需要注意什么？"
2. → Agent调用 `get_exam_preparation` 返回详细须知

## 项目结构
```
ai_medical/
├── agent/
│   ├── agent.py      # Agent核心：Agentic Loop实现
│   └── tools.py      # 5个业务工具 + 模拟数据
├── api/
│   └── main.py       # FastAPI REST接口
├── frontend/
│   └── index.html    # 单页Web界面（含Agent执行可视化）
├── demo_cli.py       # 命令行演示（带彩色工具调用展示）
├── run.py            # 一键启动脚本
└── requirements.txt
```
