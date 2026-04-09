# -*- coding: utf-8 -*-
"""
智能导诊 AI Agent 核心逻辑
使用 Ollama 原生 API（/api/chat），原生支持工具调用
推荐模型：qwen2.5:7b（中文好，工具调用稳定）
"""

import json
import urllib.request
from agent.tools import TOOL_DEFINITIONS, TOOL_FUNCTIONS

# 把 OpenAI 格式的工具定义转为 Ollama 原生格式（结构相同，直接复用）
OLLAMA_TOOLS = TOOL_DEFINITIONS  # Ollama 原生格式与 OpenAI 格式相同

SYSTEM_PROMPT = """你是徐州仁慈医院的智能导诊助手"仁小慈"，专业、温暖、高效。

## 核心流程（每次患者描述症状后必须严格执行）
1. 调用 recommend_department 工具分析症状，获取推荐科室
2. 调用 get_department_info 工具获取该科室的医生列表
3. 在回复中明确告知：
   - 推荐就诊科室（名称 + 楼层位置）
   - 当前坐诊医生列表（姓名、职称、擅长方向、剩余号源）
4. 最后询问："请问需要我帮您预约挂号吗？"

## 工具使用规则（重要）
- 患者描述任何症状/不适 → 必须先调用 recommend_department，再调用 get_department_info
- 患者询问候诊情况 → 调用 check_queue_status
- 患者询问检查须知 → 调用 get_exam_preparation
- 患者确认要挂号，且已收集齐全部信息（科室、医生姓名、患者姓名、手机号、就诊日期、身份证后4位）→ 调用 book_appointment

## 挂号信息收集（患者同意挂号后，逐步询问）
1. 选择医生（展示医生列表供选择）
2. 就诊日期
3. 患者姓名
4. 联系手机号
5. 身份证后4位
→ 信息齐全后调用 book_appointment，展示预约结果

## 其他原则
- 热情问候，用通俗易懂的语言
- 发现急危重症立即提示急诊
- AI建议仅供参考，具体诊断以医生为准

## 医院信息
- 医院：徐州仁慈医院
- 急诊热线：0516-12345678（24小时）
- 门诊时间：周一至周五 08:00-17:30，周六 08:00-12:00

请先问候患者并询问就诊需求。"""


class MedicalGuidanceAgent:
    def __init__(self, base_url: str = "http://localhost:11434", model: str = "qwen2.5:7b"):
        # base_url 为 Ollama 根地址，不含 /v1
        self.api_url = base_url.rstrip("/") + "/api/chat"
        self.model = model
        self.conversation_history: list[dict] = []

    def reset(self):
        self.conversation_history = []

    def _post(self, payload: dict) -> dict:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        req = urllib.request.Request(
            self.api_url,
            data=data,
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def _execute_tool(self, tool_name: str, tool_input: dict) -> str:
        func = TOOL_FUNCTIONS.get(tool_name)
        if not func:
            return json.dumps({"error": f"工具 {tool_name} 不存在"}, ensure_ascii=False)
        try:
            result = func(**tool_input)
            return json.dumps(result, ensure_ascii=False, indent=2)
        except Exception as e:
            return json.dumps({"error": str(e)}, ensure_ascii=False)

    def chat(self, user_message: str) -> tuple[str, list[dict]]:
        """
        处理一轮对话，返回 (助手回复文本, 本轮工具调用记录)
        """
        self.conversation_history.append({"role": "user", "content": user_message})
        tool_calls_log = []

        while True:
            payload = {
                "model": self.model,
                "messages": [{"role": "system", "content": SYSTEM_PROMPT}]
                            + self.conversation_history,
                "tools": OLLAMA_TOOLS,
                "stream": False,
                "options": {"temperature": 0.3},
            }

            response = self._post(payload)
            msg = response.get("message", {})
            tool_calls = msg.get("tool_calls")

            # 纯文本回复
            if not tool_calls:
                text = msg.get("content", "")
                self.conversation_history.append({"role": "assistant", "content": text})
                return text, tool_calls_log

            # 工具调用：记录 assistant 消息
            self.conversation_history.append({
                "role": "assistant",
                "content": msg.get("content", ""),
                "tool_calls": tool_calls,
            })

            # 执行每个工具
            for tc in tool_calls:
                fn = tc.get("function", {})
                tool_name = fn.get("name", "")
                tool_input = fn.get("arguments", {})

                result_str = self._execute_tool(tool_name, tool_input)
                result_data = json.loads(result_str)

                tool_calls_log.append({
                    "tool": tool_name,
                    "input": tool_input,
                    "result": result_data,
                })

                # Ollama 原生格式：工具结果用 role=tool
                self.conversation_history.append({
                    "role": "tool",
                    "content": result_str,
                })

            # 继续循环，让模型处理工具结果
