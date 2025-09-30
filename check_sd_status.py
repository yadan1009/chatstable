#!/usr/bin/env python3
"""
SD WebUI状态检查和重启工具
"""
import requests
import subprocess
import time
import os

def check_sd_webui_status():
    """检查SD WebUI详细状态"""
    print("🔍 检查SD WebUI状态...")
    
    try:
        # 检查基本连接
        response = requests.get("http://127.0.0.1:7860", timeout=5)
        print(f"✅ Web界面响应: {response.status_code}")
        
        # 检查API状态
        api_response = requests.get("http://127.0.0.1:7860/sdapi/v1/options", timeout=10)
        print(f"✅ API接口响应: {api_response.status_code}")
        
        # 检查进度状态
        progress_response = requests.get("http://127.0.0.1:7860/sdapi/v1/progress", timeout=5)
        if progress_response.status_code == 200:
            progress_data = progress_response.json()
            print(f"📊 当前进度: {progress_data}")
            
            if progress_data.get("progress", 0) > 0:
                print("⚠️  SD WebUI正在处理任务，请等待完成")
                return "busy"
        
        # 检查模型状态
        models_response = requests.get("http://127.0.0.1:7860/sdapi/v1/sd-models", timeout=10)
        if models_response.status_code == 200:
            models = models_response.json()
            print(f"✅ 可用模型: {len(models)}个")
        
        return "ok"
        
    except requests.exceptions.Timeout:
        print("⚠️  SD WebUI响应超时")
        return "timeout"
    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到SD WebUI")
        return "disconnected"
    except Exception as e:
        print(f"❌ 检查失败: {e}")
        return "error"

def force_restart_sd_webui():
    """强制重启SD WebUI"""
    print("🔄 强制重启SD WebUI...")
    
    # 尝试终止现有进程
    try:
        if os.name == 'nt':  # Windows
            subprocess.run(["taskkill", "/f", "/im", "python.exe", "/fi", "WINDOWTITLE eq SD*"], 
                         capture_output=True)
            time.sleep(3)
            
            # 重新启动
            subprocess.Popen(
                ["cmd", "/c", "start", "/min", "cmd", "/k", 
                 "cd /d stable-diffusion-webui && webui-user.bat"],
                shell=True
            )
        else:  # Linux/macOS
            subprocess.run(["pkill", "-f", "webui"], capture_output=True)
            time.sleep(3)
            
            # 重新启动
            subprocess.Popen(
                ["bash", "stable-diffusion-webui/webui.sh"],
                cwd="stable-diffusion-webui",
                stdout=open("sd_webui.log", "w"),
                stderr=subprocess.STDOUT
            )
        
        print("⏳ 等待重启完成...")
        
        # 等待重启
        for i in range(24):  # 最多等待2分钟
            time.sleep(5)
            try:
                response = requests.get("http://127.0.0.1:7860", timeout=3)
                if response.status_code == 200:
                    print("✅ SD WebUI重启成功！")
                    return True
            except:
                pass
            print(f"等待中... ({i*5}s/120s)")
        
        print("❌ 重启超时")
        return False
        
    except Exception as e:
        print(f"❌ 重启失败: {e}")
        return False

def main():
    """主函数"""
    print("🛠️  SD WebUI状态检查工具")
    print("=" * 40)
    
    status = check_sd_webui_status()
    
    if status == "ok":
        print("\n✅ SD WebUI状态正常")
    elif status == "busy":
        print("\n⚠️  SD WebUI正在忙碌，建议等待任务完成")
        response = input("是否等待任务完成？(y/n): ")
        if response.lower() == 'y':
            print("⏳ 等待任务完成...")
            while True:
                time.sleep(10)
                try:
                    progress_response = requests.get("http://127.0.0.1:7860/sdapi/v1/progress", timeout=5)
                    if progress_response.status_code == 200:
                        progress_data = progress_response.json()
                        progress = progress_data.get("progress", 0)
                        if progress == 0:
                            print("✅ 任务已完成!")
                            break
                        else:
                            print(f"进度: {progress:.1%}")
                except:
                    break
    elif status in ["timeout", "error"]:
        print(f"\n⚠️  SD WebUI状态异常: {status}")
        response = input("是否强制重启SD WebUI？(y/n): ")
        if response.lower() == 'y':
            force_restart_sd_webui()
    elif status == "disconnected":
        print("\n❌ SD WebUI未运行")
        response = input("是否启动SD WebUI？(y/n): ")
        if response.lower() == 'y':
            force_restart_sd_webui()

if __name__ == "__main__":
    main()