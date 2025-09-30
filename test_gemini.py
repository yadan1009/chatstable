#!/usr/bin/env python3
"""
Gemini API 测试脚本
"""
import google.generativeai as genai
import os
from dotenv import load_dotenv
import json

load_dotenv()

def test_gemini():
    """测试Gemini API"""
    api_key = os.getenv("GEMINI_API_KEY")
    
    if not api_key:
        print("❌ 未找到GEMINI_API_KEY")
        return False
    
    print(f"🔑 API密钥: {api_key[:10]}...{api_key[-4:]}")
    
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        # 测试简单对话
        test_prompt = """你好！请用JSON格式回复，包含dialogue和image_prompt两个字段：
{
  "dialogue": "你好！很高兴见到你！",
  "image_prompt": "friendly greeting scene"
}"""
        
        print("🤖 测试Gemini连接...")
        response = model.generate_content(test_prompt)
        print("✅ Gemini连接成功！")
        print(f"📝 回复: {response.text}")
        
        # 尝试解析JSON
        try:
            parsed = json.loads(response.text)
            print("✅ JSON格式正确")
            print(f"对话: {parsed.get('dialogue')}")
            print(f"图像提示: {parsed.get('image_prompt')}")
        except:
            print("⚠️  不是JSON格式，但API正常工作")
        
        return True
        
    except Exception as e:
        print(f"❌ Gemini API错误: {e}")
        return False

if __name__ == "__main__":
    print("🧪 Gemini API 测试")
    print("=" * 30)
    test_gemini()