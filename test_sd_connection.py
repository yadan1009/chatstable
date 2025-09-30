#!/usr/bin/env python3
"""
SD WebUI 连接测试脚本
"""
import requests
import time
import sys

def test_sd_connection(max_attempts=30):
    """测试SD WebUI连接"""
    url = "http://127.0.0.1:7860/sdapi/v1/options"
    
    print("🔍 测试 SD WebUI 连接...")
    print(f"目标地址: {url}")
    print("=" * 50)
    
    for attempt in range(1, max_attempts + 1):
        try:
            print(f"尝试 {attempt}/{max_attempts}: ", end="", flush=True)
            
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                print("✅ 连接成功!")
                
                # 获取基本信息
                try:
                    data = response.json()
                    print(f"SD WebUI 版本信息获取成功")
                except:
                    print("响应格式正常但无法解析JSON")
                
                # 测试模型列表
                try:
                    models_url = "http://127.0.0.1:7860/sdapi/v1/sd-models"
                    models_response = requests.get(models_url, timeout=5)
                    if models_response.status_code == 200:
                        models = models_response.json()
                        print(f"✅ 发现 {len(models)} 个可用模型:")
                        for model in models[:3]:  # 显示前3个
                            print(f"   • {model.get('title', model.get('model_name', 'Unknown'))}")
                        if len(models) > 3:
                            print(f"   ... 还有 {len(models)-3} 个模型")
                    else:
                        print("⚠️  模型列表获取失败")
                except Exception as e:
                    print(f"⚠️  模型检查失败: {e}")
                
                return True
            else:
                print(f"❌ HTTP {response.status_code}")
                
        except requests.exceptions.ConnectionError:
            print("❌ 连接失败")
        except requests.exceptions.Timeout:
            print("❌ 连接超时")
        except Exception as e:
            print(f"❌ 错误: {e}")
        
        if attempt < max_attempts:
            print("   等待5秒后重试...")
            time.sleep(5)
    
    print(f"\n💥 经过 {max_attempts} 次尝试，连接失败")
    print("\n🔧 可能的解决方案:")
    print("1. 确保 SD WebUI 已启动")
    print("2. 检查启动参数是否包含 --api")
    print("3. 确认端口 7860 未被占用")
    print("4. 检查防火墙设置")
    
    return False

if __name__ == "__main__":
    print("🎨 SD WebUI 连接测试工具")
    print("=" * 50)
    
    success = test_sd_connection()
    
    if success:
        print("\n🎉 SD WebUI 连接测试成功！")
        print("现在可以运行角色扮演程序了: python run.py")
    else:
        print("\n❌ 连接测试失败")
        
    sys.exit(0 if success else 1)