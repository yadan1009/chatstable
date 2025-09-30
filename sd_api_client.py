"""
Stable Diffusion API客户端 - 支持多种SD服务
"""
import requests
import base64
import json
import time
import asyncio
import aiohttp
from io import BytesIO
from PIL import Image
from typing import Optional, Dict, List, Tuple
import os
from dataclasses import dataclass
from enum import Enum

class SDProvider(Enum):
    """SD服务提供商"""
    LOCAL_WEBUI = "local_webui"          # 本地SD WebUI
    HUGGINGFACE = "huggingface"          # Hugging Face Inference API
    REPLICATE = "replicate"              # Replicate API
    OPENAI_DALLE = "openai_dalle"        # OpenAI DALL-E (备用)

@dataclass
class GenerationParams:
    """生成参数"""
    prompt: str
    negative_prompt: str = ""
    width: int = 512
    height: int = 512
    steps: int = 30
    cfg_scale: float = 7.0
    sampler: str = "DPM++ 2M Karras"
    seed: int = -1
    batch_size: int = 1

class SDAPIClient:
    """Stable Diffusion API客户端"""
    
    def __init__(self, provider: SDProvider = SDProvider.LOCAL_WEBUI):
        self.provider = provider
        # 支持从环境变量自定义SD WebUI地址
        sd_url = os.getenv("SD_API_URL", "http://127.0.0.1:7860")
        self.base_urls = {
            SDProvider.LOCAL_WEBUI: sd_url,
            SDProvider.HUGGINGFACE: "https://api-inference.huggingface.co",
            SDProvider.REPLICATE: "https://api.replicate.com/v1",
        }
        
        # API密钥
        self.api_keys = {
            SDProvider.HUGGINGFACE: os.getenv("HUGGINGFACE_API_KEY"),
            SDProvider.REPLICATE: os.getenv("REPLICATE_API_TOKEN"),
            SDProvider.OPENAI_DALLE: os.getenv("OPENAI_API_KEY"),
        }
        
        self.session = requests.Session()
        self.timeout = 120
        
    def get_available_models(self) -> List[str]:
        """获取可用的SD模型列表"""
        if self.provider != SDProvider.LOCAL_WEBUI:
            return []
        
        try:
            response = self.session.get(
                f"{self.base_urls[self.provider]}/sdapi/v1/sd-models",
                timeout=10
            )
            if response.status_code == 200:
                models = response.json()
                return [model["title"] for model in models]
        except Exception as e:
            print(f"获取模型列表失败: {e}")
        
        return []
    
    def get_current_model(self) -> Optional[str]:
        """获取当前使用的模型"""
        if self.provider != SDProvider.LOCAL_WEBUI:
            return None
        
        try:
            response = self.session.get(
                f"{self.base_urls[self.provider]}/sdapi/v1/options",
                timeout=10
            )
            if response.status_code == 200:
                options = response.json()
                return options.get("sd_model_checkpoint", None)
        except Exception as e:
            print(f"获取当前模型失败: {e}")
        
        return None
    
    def set_model(self, model_name: str) -> bool:
        """切换SD模型"""
        if self.provider != SDProvider.LOCAL_WEBUI:
            print("只有本地WebUI支持模型切换")
            return False
        
        try:
            payload = {
                "sd_model_checkpoint": model_name
            }
            response = self.session.post(
                f"{self.base_urls[self.provider]}/sdapi/v1/options",
                json=payload,
                timeout=30  # 模型加载可能需要更长时间
            )
            if response.status_code == 200:
                print(f"✅ 模型切换成功: {model_name}")
                return True
            else:
                print(f"❌ 模型切换失败: {response.status_code}")
                return False
        except Exception as e:
            print(f"模型切换错误: {e}")
            return False
        
    def test_connection(self) -> bool:
        """测试API连接"""
        try:
            if self.provider == SDProvider.LOCAL_WEBUI:
                # 首先测试基本连接
                try:
                    response = self.session.get(
                        f"{self.base_urls[self.provider]}/sdapi/v1/options",
                        timeout=10
                    )
                    return response.status_code == 200
                except requests.exceptions.ConnectionError:
                    # 尝试alternative endpoints
                    try:
                        response = self.session.get(
                            f"{self.base_urls[self.provider]}/internal/ping",
                            timeout=5
                        )
                        return response.status_code == 200
                    except:
                        print(f"无法连接到本地SD WebUI: {self.base_urls[self.provider]}")
                        print("请确保SD WebUI已启动并包含 --api 参数")
                        return False
            
            elif self.provider == SDProvider.HUGGINGFACE:
                if not self.api_keys[self.provider]:
                    return False
                # 简单测试请求
                headers = {"Authorization": f"Bearer {self.api_keys[self.provider]}"}
                response = self.session.get(
                    "https://api-inference.huggingface.co/models/runwayml/stable-diffusion-v1-5",
                    headers=headers,
                    timeout=10
                )
                return response.status_code in [200, 503]  # 503表示模型正在加载
            
            return False
            
        except Exception as e:
            print(f"连接测试失败: {e}")
            return False
    
    def generate_image_local_webui(self, params: GenerationParams) -> Optional[Image.Image]:
        """使用本地SD WebUI生成图像"""
        payload = {
            "prompt": params.prompt,
            "negative_prompt": params.negative_prompt,
            "width": params.width,
            "height": params.height,
            "steps": params.steps,
            "cfg_scale": params.cfg_scale,
            "sampler_name": params.sampler,
            "seed": params.seed,
            "batch_size": params.batch_size,
            "n_iter": 1,
            "restore_faces": True,
            "tiling": False,
            "do_not_save_samples": True,
            "do_not_save_grid": True
        }
        
        try:
            print(f"🔄 发送图像生成请求到SD WebUI...")
            response = self.session.post(
                f"{self.base_urls[SDProvider.LOCAL_WEBUI]}/sdapi/v1/txt2img",
                json=payload,
                timeout=self.timeout
            )
            print(f"📡 收到SD WebUI响应，状态码: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                if "images" in result and result["images"]:
                    # 解码base64图像
                    try:
                        image_data = base64.b64decode(result["images"][0])
                        image = Image.open(BytesIO(image_data))
                        return image
                    except Exception as e:
                        print(f"图像解码错误: {e}")
                        return None
                else:
                    print(f"WebUI API返回格式错误: {result}")
                    return None
            else:
                print(f"WebUI API错误: {response.status_code}")
                try:
                    error_detail = response.json()
                    print(f"错误详情: {error_detail}")
                except:
                    print(f"响应内容: {response.text[:200]}")
                return None
                
        except requests.exceptions.Timeout:
            print("⚠️  WebUI API超时，可能是SD正在处理大量请求")
            print("💡 建议：等待当前生成完成，或重启SD WebUI")
        except requests.exceptions.ConnectionError:
            print("❌ 无法连接到SD WebUI，请检查是否正在运行")
        except Exception as e:
            print(f"❌ WebUI API错误: {e}")
            
        return None
    
    def generate_image_huggingface(self, params: GenerationParams) -> Optional[Image.Image]:
        """使用Hugging Face API生成图像"""
        if not self.api_keys[SDProvider.HUGGINGFACE]:
            print("缺少Hugging Face API密钥")
            return None
        
        headers = {
            "Authorization": f"Bearer {self.api_keys[SDProvider.HUGGINGFACE]}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "inputs": params.prompt,
            "parameters": {
                "negative_prompt": params.negative_prompt,
                "width": params.width,
                "height": params.height,
                "num_inference_steps": params.steps,
                "guidance_scale": params.cfg_scale,
                "seed": params.seed if params.seed != -1 else None
            }
        }
        
        # 使用高质量模型
        model_url = f"{self.base_urls[SDProvider.HUGGINGFACE]}/models/runwayml/stable-diffusion-v1-5"
        
        try:
            response = self.session.post(
                model_url,
                headers=headers,
                json=payload,
                timeout=self.timeout
            )
            
            if response.status_code == 200:
                image_bytes = response.content
                image = Image.open(BytesIO(image_bytes))
                return image
            elif response.status_code == 503:
                print("模型正在加载中，请稍后重试")
            else:
                print(f"Hugging Face API错误: {response.status_code}, {response.text}")
                
        except Exception as e:
            print(f"Hugging Face API错误: {e}")
            
        return None
    
    def generate_image_replicate(self, params: GenerationParams) -> Optional[Image.Image]:
        """使用Replicate API生成图像"""
        if not self.api_keys[SDProvider.REPLICATE]:
            print("缺少Replicate API密钥")
            return None
        
        headers = {
            "Authorization": f"Token {self.api_keys[SDProvider.REPLICATE]}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "version": "ac732df83cea7fff18b8472768c88ad041fa750ff7682a21affe81863cbe77e4",  # SD 1.5
            "input": {
                "prompt": params.prompt,
                "negative_prompt": params.negative_prompt,
                "width": params.width,
                "height": params.height,
                "num_inference_steps": params.steps,
                "guidance_scale": params.cfg_scale,
                "scheduler": "K_EULER",
                "seed": params.seed if params.seed != -1 else None
            }
        }
        
        try:
            # 创建预测
            response = self.session.post(
                f"{self.base_urls[SDProvider.REPLICATE]}/predictions",
                headers=headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 201:
                prediction = response.json()
                prediction_id = prediction["id"]
                
                # 轮询结果
                max_attempts = 60  # 最多等待5分钟
                for _ in range(max_attempts):
                    time.sleep(5)
                    
                    status_response = self.session.get(
                        f"{self.base_urls[SDProvider.REPLICATE]}/predictions/{prediction_id}",
                        headers=headers,
                        timeout=10
                    )
                    
                    if status_response.status_code == 200:
                        status_data = status_response.json()
                        
                        if status_data["status"] == "succeeded":
                            image_url = status_data["output"][0]
                            # 下载图像
                            img_response = self.session.get(image_url, timeout=30)
                            if img_response.status_code == 200:
                                image = Image.open(BytesIO(img_response.content))
                                return image
                        elif status_data["status"] == "failed":
                            print(f"Replicate生成失败: {status_data.get('error', '未知错误')}")
                            break
                
                print("Replicate API超时")
            else:
                print(f"Replicate API错误: {response.status_code}, {response.text}")
                
        except Exception as e:
            print(f"Replicate API错误: {e}")
            
        return None
    
    def generate_image_openai_dalle(self, params: GenerationParams) -> Optional[Image.Image]:
        """使用OpenAI DALL-E生成图像（备用方案）"""
        if not self.api_keys[SDProvider.OPENAI_DALLE]:
            print("缺少OpenAI API密钥")
            return None
        
        try:
            import openai
            client = openai.OpenAI(api_key=self.api_keys[SDProvider.OPENAI_DALLE])
            
            # DALL-E 3 参数调整
            size = "1024x1024" if params.width >= 1024 or params.height >= 1024 else "512x512"
            
            response = client.images.generate(
                model="dall-e-3",
                prompt=params.prompt[:1000],  # DALL-E有长度限制
                size=size,
                quality="standard",
                n=1
            )
            
            # 下载图像
            image_url = response.data[0].url
            img_response = self.session.get(image_url, timeout=30)
            if img_response.status_code == 200:
                image = Image.open(BytesIO(img_response.content))
                # 调整尺寸
                if image.size != (params.width, params.height):
                    image = image.resize((params.width, params.height), Image.Resampling.LANCZOS)
                return image
                
        except Exception as e:
            print(f"DALL-E API错误: {e}")
            
        return None
    
    def generate_image(self, params: GenerationParams) -> Optional[Image.Image]:
        """生成图像（自动选择可用的API）"""
        # 按优先级尝试不同的API
        generators = {
            SDProvider.LOCAL_WEBUI: self.generate_image_local_webui,
            SDProvider.HUGGINGFACE: self.generate_image_huggingface,
            SDProvider.REPLICATE: self.generate_image_replicate,
            SDProvider.OPENAI_DALLE: self.generate_image_openai_dalle,
        }
        
        # 首先尝试配置的提供商（带重试）
        if self.provider in generators:
            print(f"🎯 尝试使用 {self.provider.value}")
            
            # 如果是本地WebUI，先检查连接
            if self.provider == SDProvider.LOCAL_WEBUI:
                if not self.test_connection():
                    print("❌ SD WebUI连接失败，请检查是否正在运行")
                    return None
                print("✅ SD WebUI连接正常")
            
            # 尝试生成（带重试）
            for attempt in range(2):  # 最多重试1次
                print(f"🔄 生成尝试 {attempt + 1}/2")
                image = generators[self.provider](params)
                if image:
                    print("✅ 图像生成成功！")
                    return image
                elif attempt == 0:
                    print("⚠️  第一次尝试失败，等待5秒后重试...")
                    time.sleep(5)
        
        # 如果失败，尝试其他可用的API
        print("🔄 主要API失败，尝试备用API...")
        for provider, generator in generators.items():
            if provider != self.provider:
                if provider == SDProvider.LOCAL_WEBUI and not self.test_connection():
                    continue
                if provider in [SDProvider.HUGGINGFACE, SDProvider.REPLICATE, SDProvider.OPENAI_DALLE]:
                    if not self.api_keys.get(provider):
                        continue
                
                print(f"🎯 尝试使用 {provider.value}")
                image = generator(params)
                if image:
                    print(f"✅ 备用API {provider.value} 生成成功！")
                    return image
        
        print("❌ 所有API都失败了")
        return None
    
    async def generate_image_async(self, params: GenerationParams) -> Optional[Image.Image]:
        """异步生成图像"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self.generate_image, params)
    
    def generate_variations(self, base_params: GenerationParams, num_variations: int = 4) -> List[Image.Image]:
        """生成变体图像"""
        images = []
        
        for i in range(num_variations):
            # 轻微调整参数
            varied_params = GenerationParams(
                prompt=base_params.prompt,
                negative_prompt=base_params.negative_prompt,
                width=base_params.width,
                height=base_params.height,
                steps=base_params.steps,
                cfg_scale=base_params.cfg_scale + (i * 0.5 - 1),  # 调整CFG
                sampler=base_params.sampler,
                seed=base_params.seed + i if base_params.seed != -1 else -1
            )
            
            image = self.generate_image(varied_params)
            if image:
                images.append(image)
        
        return images
    
    def optimize_prompt_for_provider(self, prompt: str) -> str:
        """根据提供商优化提示词"""
        if self.provider == SDProvider.OPENAI_DALLE:
            # DALL-E喜欢更自然的描述
            # 移除一些技术性关键词
            technical_terms = [
                "masterpiece", "best quality", "ultra detailed",
                "()", "[]", "high res", "4k", "8k"
            ]
            optimized = prompt
            for term in technical_terms:
                optimized = optimized.replace(term, "")
            
            # 清理多余的逗号和空格
            optimized = ", ".join([part.strip() for part in optimized.split(",") if part.strip()])
            
            return optimized
        
        return prompt

# 预设生成参数
PRESET_PARAMS = {
    "High Quality": GenerationParams(
        prompt="",
        negative_prompt="low quality, worst quality, bad anatomy, bad hands, bad face, ugly, blurry",
        width=768,
        height=768,
        steps=50,
        cfg_scale=8.0,
        sampler="DPM++ 2M Karras"
    ),
    
    "Fast": GenerationParams(
        prompt="",
        negative_prompt="low quality, bad anatomy",
        width=512,
        height=512,
        steps=20,
        cfg_scale=7.0,
        sampler="Euler a"
    ),
    
    "Portrait": GenerationParams(
        prompt="",
        negative_prompt="low quality, bad anatomy, bad hands, bad face, ugly, blurry, extra limbs",
        width=512,
        height=768,
        steps=40,
        cfg_scale=7.5,
        sampler="DPM++ 2M Karras"
    ),
    
    "Scene": GenerationParams(
        prompt="",
        negative_prompt="low quality, bad anatomy, blurry, distorted",
        width=768,
        height=512,
        steps=35,
        cfg_scale=7.0,
        sampler="DPM++ 2M Karras"
    )
}
