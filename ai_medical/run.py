"""
启动脚本：一键运行智能导诊AI Agent系统（Ollama 本地模型版）
"""

import os
import sys
import subprocess


def check_ollama():
    """检查 Ollama 是否运行"""
    import urllib.request
    try:
        urllib.request.urlopen("http://localhost:11434", timeout=2)
        print("✅ Ollama 服务正在运行")
    except Exception:
        print("❌ Ollama 未启动，请先运行：ollama serve")
        print("   或确认 Ollama 已安装：https://ollama.com")
        sys.exit(1)


def check_model():
    from dotenv import load_dotenv
    load_dotenv()
    model = os.getenv("OLLAMA_MODEL", "qwen2.5:7b")
    print(f"📦 目标模型：{model}")

    # 检查模型是否已拉取
    result = subprocess.run(["ollama", "list"], capture_output=True, text=True)
    model_name = model.split(":")[0]
    if model_name not in result.stdout:
        print(f"⚠️  模型 {model} 未下载，正在拉取（首次需要时间）...")
        subprocess.run(["ollama", "pull", model])
    else:
        print(f"✅ 模型 {model} 已就绪")


def main():
    from dotenv import load_dotenv
    load_dotenv()

    check_ollama()
    check_model()

    import uvicorn
    model = os.getenv("OLLAMA_MODEL", "qwen2.5:7b")
    print(f"\n🏥 徐州仁慈医院 · 智能导诊AI Agent 启动中...")
    print(f"🤖 后端模型：{model}（本地 Ollama）")
    print(f"📍 访问地址：http://localhost:8000")
    print(f"📖 API 文档：http://localhost:8000/docs")
    print("按 Ctrl+C 停止服务\n")

    uvicorn.run(
        "api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info",
    )


if __name__ == "__main__":
    main()
