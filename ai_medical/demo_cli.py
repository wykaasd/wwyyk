"""
命令行演示模式（无需浏览器，面试备用）
展示 Agent 多轮对话和工具调用过程
"""

import os
import json
from dotenv import load_dotenv

load_dotenv()

from agent.agent import MedicalGuidanceAgent

RESET = "\033[0m";  BOLD   = "\033[1m"
BLUE  = "\033[94m"; GREEN  = "\033[92m"
YELLOW= "\033[93m"; CYAN   = "\033[96m"
GRAY  = "\033[90m"


def print_banner():
    model = os.getenv("OLLAMA_MODEL", "qwen2.5:7b")
    print(f"""
{BLUE}{BOLD}╔══════════════════════════════════════════════════════╗
║      徐州仁慈医院 · 智能导诊AI Agent 演示系统          ║
║      Powered by Ollama · {model:<28}║
╚══════════════════════════════════════════════════════╝{RESET}
{GRAY}输入 'quit' 退出  'reset' 重置对话  'demo' 运行完整演示{RESET}
""")


TOOL_NAMES = {
    "recommend_department": "科室推荐",
    "get_department_info":  "科室信息查询",
    "book_appointment":     "预约挂号",
    "check_queue_status":   "候诊查询",
    "get_exam_preparation": "检查须知",
}


def print_tool_call(tool_name: str, tool_input: dict, result: dict):
    name = TOOL_NAMES.get(tool_name, tool_name)
    print(f"\n  {YELLOW}┌─ Agent 工具调用: 🔧 {name}{RESET}")
    print(f"  {YELLOW}│  输入: {json.dumps(tool_input, ensure_ascii=False)}{RESET}")

    if "recommended_departments" in result:
        for d in result["recommended_departments"][:2]:
            print(f"  {YELLOW}│  → 推荐: {d['name']} (匹配度 {d['match_score']}%){RESET}")
    elif "appointment" in result:
        appt = result["appointment"]
        print(f"  {YELLOW}│  → 预约号: {appt['appointment_no']}  排队: {appt['queue_number']}号{RESET}")
    elif "doctors" in result:
        docs = ", ".join(d["name"] for d in result["doctors"][:2])
        print(f"  {YELLOW}│  → 位置: {result.get('location','')}  医生: {docs}{RESET}")
    elif "estimated_wait_minutes" in result:
        print(f"  {YELLOW}│  → 候诊 {result.get('total_waiting',0)} 人，约 {result.get('estimated_wait_minutes',0)} 分钟{RESET}")
    else:
        for k, v in list(result.items())[:3]:
            print(f"  {YELLOW}│  → {k}: {str(v)[:60]}{RESET}")

    print(f"  {YELLOW}└──────────────────────────────────────{RESET}")


DEMO_SCRIPT = [
    ("我最近头痛、头晕，有时候手麻，请问应该看什么科？", "症状 → 科室推荐"),
    ("神经科候诊情况怎么样？有哪些医生？",               "候诊查询 + 科室信息"),
    ("我想预约刘伟主任，明天上午",                        "开始预约流程（多轮收集信息）"),
]


def run_demo(agent: MedicalGuidanceAgent):
    print(f"\n{CYAN}{BOLD}=== 演示：头痛头晕患者完整就诊流程 ==={RESET}\n")
    for user_msg, label in DEMO_SCRIPT:
        print(f"{GRAY}[场景: {label}]{RESET}")
        print(f"{GREEN}{BOLD}患者: {user_msg}{RESET}")
        reply, tool_calls = agent.chat(user_msg)
        for tc in tool_calls:
            print_tool_call(tc["tool"], tc["input"], tc["result"])
        print(f"\n{BLUE}{BOLD}仁小慈: {reply}{RESET}\n")
        print(f"{GRAY}{'─' * 60}{RESET}\n")
        input("按 Enter 继续...")


def make_agent() -> MedicalGuidanceAgent:
    base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")
    model    = os.getenv("OLLAMA_MODEL",    "qwen2.5:7b")
    return MedicalGuidanceAgent(base_url=base_url, model=model)


def main():
    print_banner()
    agent = make_agent()

    print(f"{GRAY}[Agent 初始化...]{RESET}")
    try:
        reply, _ = agent.chat("你好")
    except Exception as e:
        print(f"\n❌ 连接 Ollama 失败：{e}")
        print("请确认：")
        print("  1. Ollama 已启动：ollama serve")
        print(f"  2. 模型已拉取：ollama pull {os.getenv('OLLAMA_MODEL','qwen2.5:7b')}")
        return

    print(f"{BLUE}{BOLD}仁小慈: {reply}{RESET}\n")

    while True:
        try:
            user_input = input(f"{GREEN}患者: {RESET}").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n再见！")
            break

        if not user_input:
            continue
        if user_input.lower() == "quit":
            break
        if user_input.lower() == "reset":
            agent.reset()
            print(f"{GRAY}对话已重置{RESET}")
            reply, _ = agent.chat("你好")
            print(f"{BLUE}{BOLD}仁小慈: {reply}{RESET}\n")
            continue
        if user_input.lower() == "demo":
            run_demo(agent)
            continue

        reply, tool_calls = agent.chat(user_input)
        for tc in tool_calls:
            print_tool_call(tc["tool"], tc["input"], tc["result"])
        print(f"\n{BLUE}{BOLD}仁小慈: {reply}{RESET}\n")


if __name__ == "__main__":
    main()
