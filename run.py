#!/usr/bin/env python3
"""
Startup Script - AI Role-Playing Chat + Text-to-Image System
"""
import subprocess
import sys
import os
import time
import requests
from pathlib import Path

def check_dependencies():
    """Check if dependencies are installed"""
    try:
        import streamlit
        import openai
        import requests
        import PIL
        print("✅ Dependencies check passed")
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("Please run: pip install -r requirements.txt")
        return False

def check_env_file():
    """Check for environment variable configuration"""
    env_file = Path(".env")
    if not env_file.exists():
        print("⚠️  .env file not found")
        print("Please create a .env file and configure the following variables:")
        print("""
GEMINI_API_KEY=your_gemini_api_key_here
SD_API_URL=http://127.0.0.1:7860
# --- Optional ---
OPENAI_API_KEY=your_openai_api_key_here (backup)
HUGGINGFACE_API_KEY=your_huggingface_api_key_here
REPLICATE_API_TOKEN=your_replicate_api_token_here
        """)
        
        # Create a sample config file
        with open("config_template.env", "w", encoding="utf-8") as f:
            f.write("""# Gemini API Configuration (Required)
GEMINI_API_KEY=your_gemini_api_key_here

# Stable Diffusion WebUI Configuration (Local)
SD_API_URL=http://127.0.0.1:7860

# --- Optional ---

# OpenAI API Configuration (Backup)
OPENAI_API_KEY=your_openai_api_key_here

# Hugging Face API Configuration
HUGGINGFACE_API_KEY=your_huggingface_api_key_here

# Replicate API Configuration
REPLICATE_API_TOKEN=your_replicate_api_token_here
""")
        print("✅ Sample config_template.env created, please rename to .env and fill in your API keys")
        return False
    else:
        # Check if .env file contains GEMINI_API_KEY
        with open(env_file, "r", encoding="utf-8") as f:
            content = f.read()
            if "GEMINI_API_KEY" not in content or "your_gemini_api_key_here" in content:
                print("⚠️  GEMINI_API_KEY is missing or not configured in the .env file")
                print("Please make sure GEMINI_API_KEY is correctly configured in your .env file")
                return False
        print("✅ .env configuration file found")
        return True

def check_sd_webui_running():
    """检查SD WebUI是否运行"""
    try:
        response = requests.get("http://127.0.0.1:7860", timeout=5)
        return response.status_code == 200
    except:
        return False

def start_sd_webui():
    """启动SD WebUI"""
    webui_path = Path("stable-diffusion-webui")
    
    if not webui_path.exists():
        print("❌ 找不到stable-diffusion-webui目录")
        return False
    
    print("🚀 启动Stable Diffusion WebUI...")
    print("⏳ 这可能需要几分钟时间，请稍等...")
    
    # 根据操作系统选择启动脚本
    if os.name == 'nt':  # Windows
        startup_script = webui_path / "webui-user.bat"
        if not startup_script.exists():
            print("❌ 找不到webui-user.bat启动脚本")
            return False
        
        # 在新窗口启动
        subprocess.Popen(
            ["cmd", "/c", "start", "/min", "cmd", "/k", f"cd /d {webui_path} && webui-user.bat"],
            shell=True
        )
    else:  # Linux/macOS
        startup_script = webui_path / "webui.sh"
        if not startup_script.exists():
            print("❌ 找不到webui.sh启动脚本")
            return False
        
        # 在后台启动
        subprocess.Popen(
            ["bash", str(startup_script)],
            cwd=str(webui_path),
            stdout=open("sd_webui.log", "w"),
            stderr=subprocess.STDOUT
        )
    
    # 等待启动完成
    print("🔄 等待SD WebUI启动完成...")
    max_wait = 120  # 最多等待2分钟
    
    for i in range(max_wait):
        time.sleep(5)
        if check_sd_webui_running():
            print("✅ SD WebUI启动成功！")
            time.sleep(10)  # 额外等待API完全就绪
            return True
        
        if i % 6 == 0:  # 每30秒显示一次进度
            print(f"等待中... ({i*5}s/{max_wait*5}s)")
    
    print("❌ SD WebUI启动超时")
    return False

def main():
    """Main function"""
    print("🎭 AI Role-Playing Chat + Text-to-Image System")
    print("=" * 50)
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Check config file
    env_exists = check_env_file()
    
    if not env_exists:
        response = input("\nContinue starting the application? (y/n): ")
        if response.lower() != 'y':
            print("Please configure your .env file and run again")
            sys.exit(1)
    
    # 检查并启动SD WebUI
    print("\n🔍 检查SD WebUI状态...")
    if not check_sd_webui_running():
        print("SD WebUI未运行，正在启动...")
        if not start_sd_webui():
            print("⚠️  SD WebUI启动失败，但仍可继续使用其他图像生成服务")
            input("按Enter继续启动主程序...")
    else:
        print("✅ SD WebUI已在运行")
    
    print("\n🚀 Starting Streamlit application...")
    print("🌐 程序将在浏览器中打开: http://localhost:8501")
    print("\n💡 使用说明:")
    print("  1. 在侧边栏配置角色和场景")
    print("  2. 点击\"🔍 Test Connection\"测试SD连接")
    print("  3. 初始化角色后即可开始对话")
    print("  4. 每条对话都会生成对应的场景图像")
    print("\n📝 提示词将在控制台显示并保存到prompt_log.txt")
    print("\n按 Ctrl+C 可停止程序\n")
    
    try:
        # Start the streamlit application
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "main.py",
            "--server.address", "localhost",
            "--server.port", "8501",
            "--browser.gatherUsageStats", "false"
        ])
    except KeyboardInterrupt:
        print("\n👋 Application exited")
    except Exception as e:
        print(f"❌ Startup failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
