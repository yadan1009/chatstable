import streamlit as st
import openai
import google.generativeai as genai
import json
import copy
from typing import Dict, List, Tuple, Optional
from PIL import Image
import os
from dotenv import load_dotenv

# 导入自定义模块
from consistency_manager import (
    ConsistencyManager, CharacterProfile, ConsistencyLevel, PRESET_CHARACTERS
)
from sd_api_client import SDAPIClient, SDProvider, GenerationParams, PRESET_PARAMS

# 加载环境变量
load_dotenv()

class RolePlayImageBot:
    def __init__(self):
        # API配置
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        self.gemini_api_key = os.getenv("GEMINI_API_KEY")
        
        # 初始化客户端
        self.openai_client = openai.OpenAI(api_key=self.openai_api_key) if self.openai_api_key else None
        if self.gemini_api_key:
            genai.configure(api_key=self.gemini_api_key)
            self.gemini_client = genai.GenerativeModel('gemini-2.5-pro')
        else:
            self.gemini_client = None
        
        # 一致性管理器
        self.consistency_manager = ConsistencyManager(ConsistencyLevel.MODERATE)
        
        # SD API客户端
        self.sd_client = SDAPIClient(SDProvider.LOCAL_WEBUI)
        
        # 对话历史
        self.conversation_history = []
        
    def initialize_character(self, character_profile: CharacterProfile, scene_setting: str):
        """初始化角色和场景设置"""
        # 设置角色档案
        self.consistency_manager.set_character(character_profile)
        
        # 设置场景
        self.consistency_manager.scene_context.location = scene_setting
        
        # 清空对话历史
        self.conversation_history = []
        
    def initialize_character_simple(self, character_name: str, character_description: str, scene_setting: str):
        """简单方式初始化角色"""
        # 创建简单的角色档案
        character_profile = CharacterProfile(
            name=character_name,
            base_appearance=character_description,
            clothing="",
            accessories="",
            personality="",
            style_keywords=["anime style", "high quality"],
            unique_features=[character_description]
        )
        
        self.initialize_character(character_profile, scene_setting)
    
    def _format_conversation_history(self) -> str:
        """格式化对话历史"""
        if not self.conversation_history:
            return "None"
        
        formatted = []
        for msg in self.conversation_history[-5:]:  # 最近5轮对话
            role = "User" if msg["role"] == "user" else "Assistant"
            formatted.append(f"{role}: {msg['content']}")
        
        return "\n".join(formatted)
        
    def generate_dual_response(self, user_input: str) -> Tuple[str, str]:
        """生成双输出：对话回复 + 图像描述"""
        
        # 优先使用Gemini，如果不可用则使用OpenAI
        if self.gemini_client:
            return self._generate_with_gemini(user_input)
        elif self.openai_client:
            return self._generate_with_openai(user_input)
        else:
            return "Please configure Gemini or OpenAI API key", ""
    
    def _generate_with_gemini(self, user_input: str) -> Tuple[str, str]:
        """Use Gemini to generate a response"""
        
        if not self.consistency_manager.character_profile:
            return "Please initialize a character first", ""
        
        character = self.consistency_manager.character_profile
        
        # Build the system prompt
        system_prompt = f"""You are a role-playing AI. You must output two types of content simultaneously:

Character Information:
- Name: {character.name}
- Appearance: {character.base_appearance}
- Clothing: {character.clothing}
- Personality: {character.personality}

Current Scene: {self.consistency_manager.scene_context.location}

You must output in JSON format with two fields:
1. "dialogue": The character's dialogue response (natural, vivid role-playing that reflects the character's personality).
2. "image_prompt": A detailed image description for the scene (in English, suitable for Stable Diffusion).

Image Prompt Requirements:
CRITICAL: Use comma-separated TAGS, NOT sentences. Each concept should be a separate tag. And there should be onlt one character in the image prompt.
Format structure: [character_identity], [appearance_details], [specific_action], [expression], [environment], [lighting], [art_style]

DETAILED GUIDELINES:
- Character: Name + race/type (e.g., "Elara, elf mage")(only one character in the image prompt)
- Appearance: Individual features (e.g., "silver hair", "green eyes", "dark blue robe")
- Action: Single clear pose/action (e.g., "raising hands above head", "casting spell", "reading book")
- Expression: Separate emotion tag (e.g., "curious expression", "gentle smile", "determined look")
- Environment: Key location elements (e.g., "ancient library", "floating books", "mystical runes")
- Lighting: Atmosphere (e.g., "soft lighting", "dramatic shadows", "magical glow")
- Style: Art quality tags (e.g., "fantasy illustration", "detailed art", "professional artwork")

ACTION TAGS (use one): sitting, standing, walking, running, casting spell, reading, writing, fighting, dancing, sleeping, eating, talking, thinking, looking around, reaching for something, holding object, pointing, waving, kneeling, lying down

EXPRESSION TAGS (use one): happy expression, sad expression, angry expression, surprised expression, curious expression, determined expression, gentle expression, worried expression, excited expression, calm expression

GOOD example: "Elara, elf mage, silver hair, green eyes, dark blue magical robe, raising hands above head, channeling magic energy, curious expression, ancient library, floating books, magical lighting, fantasy illustration"
BAD example: "Elara stands gracefully in a vast ancient library while raising both hands with elegant fingers as if channeling celestial energy"

Example Format:
{{
  "dialogue": "The character's dialogue content.",
  "image_prompt": "Elara, elf mage, silver hair, green eyes, dark blue robe with golden belt, raising hands above head, channeling magic, curious expression, ancient library, floating books, glowing runes, soft lighting, fantasy art"
}}

Conversation History:
{self._format_conversation_history()}

User Input: {user_input}

Please respond in JSON format:"""
        
        try:
            response = self.gemini_client.generate_content(system_prompt)
            content = response.text
            
            # Clean the response to extract the JSON part
            if '```json' in content:
                content = content.split('```json')[1].split('```')[0]
            content = content.strip()

            # Parse the JSON response
            try:
                parsed_response = json.loads(content)
                dialogue = parsed_response.get("dialogue", "Error: Could not parse dialogue from model response.")
                image_prompt = parsed_response.get("image_prompt", "")
            except json.JSONDecodeError:
                # If it's not JSON, treat the whole response as the dialogue
                dialogue = content
                image_prompt = "" # Do not generate an image if parsing fails
            
            # Enhance the image prompt using the consistency manager
            if image_prompt:
                image_prompt = self.consistency_manager.generate_enhanced_prompt(image_prompt, dialogue)
            
            # Update conversation history
            self.conversation_history.append({"role": "user", "content": user_input})
            self.conversation_history.append({"role": "assistant", "content": dialogue})
            
            return dialogue, image_prompt
            
        except Exception as e:
            error_msg = f"Gemini API Error: {e}"
            print(error_msg)
            if hasattr(st, 'error'):
                st.error(error_msg)
            return "Sorry, I can't respond right now. Please check the Gemini API configuration.", ""
    
    def _generate_with_openai(self, user_input: str) -> Tuple[str, str]:
        """Use OpenAI to generate a response"""
        
        if not self.consistency_manager.character_profile:
            return "Please initialize a character first", ""
        
        character = self.consistency_manager.character_profile
        
        # 构建系统prompt
        system_prompt = f"""You are a role-playing AI. You must output two types of content simultaneously:

Character Information:
- Name: {character.name}
- Appearance: {character.base_appearance}
- Clothing: {character.clothing}
- Personality: {character.personality}

Current Scene: {self.consistency_manager.scene_context.location}

You must output in JSON format with two fields:
1. "dialogue": The character's dialogue response (natural, vivid role-playing that reflects the character's personality).
2. "image_prompt": A detailed image description for the scene (in English, suitable for Stable Diffusion).

Image Prompt Requirements:
CRITICAL: Use comma-separated TAGS, NOT sentences. Each concept should be a separate tag.And there should be onlt one character in the image prompt.
Format structure: [character_identity], [appearance_details], [specific_action], [expression], [environment], [lighting], [art_style]

DETAILED GUIDELINES:
- Character: Name + race/type (e.g., "Elara, elf mage")(only one character in the image prompt)
- Appearance: Individual features (e.g., "silver hair", "green eyes", "dark blue robe")
- Action: Single clear pose/action (e.g., "raising hands above head", "casting spell", "reading book")
- Expression: Separate emotion tag (e.g., "curious expression", "gentle smile", "determined look")
- Environment: Key location elements (e.g., "ancient library", "floating books", "mystical runes")
- Lighting: Atmosphere (e.g., "soft lighting", "dramatic shadows", "magical glow")
- Style: Art quality tags (e.g., "fantasy illustration", "detailed art", "professional artwork")

ACTION TAGS (use one): sitting, standing, walking, running, casting spell, reading, writing, fighting, dancing, sleeping, eating, talking, thinking, looking around, reaching for something, holding object, pointing, waving, kneeling, lying down

EXPRESSION TAGS (use one): happy expression, sad expression, angry expression, surprised expression, curious expression, determined expression, gentle expression, worried expression, excited expression, calm expression

GOOD example: "Elara, elf mage, silver hair, green eyes, dark blue magical robe, raising hands above head, channeling magic energy, curious expression, ancient library, floating books, magical lighting, fantasy illustration"
BAD example: "Elara stands gracefully in a vast ancient library while raising both hands with elegant fingers as if channeling celestial energy"

Example Format:
{{
  "dialogue": "The character's dialogue content.",
  "image_prompt": "Elara, elf mage, silver hair, green eyes, dark blue robe with golden belt, raising hands above head, channeling magic, curious expression, ancient library, floating books, glowing runes, soft lighting, fantasy art"
}}"""

        # 构建对话历史
        messages = [{"role": "system", "content": system_prompt}]
        
        # 添加对话历史（最近5轮）
        for msg in self.conversation_history[-5:]:
            messages.append(msg)
            
        # 添加用户输入
        messages.append({"role": "user", "content": user_input})
        
        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-4",
                messages=messages,
                temperature=0.8,
                max_tokens=1000
            )
            
            # 解析JSON回复
            content = response.choices[0].message.content
            try:
                parsed_response = json.loads(content)
                dialogue = parsed_response.get("dialogue", content)
                image_prompt = parsed_response.get("image_prompt", "")
            except json.JSONDecodeError:
                # 如果不是JSON格式，尝试简单分割
                dialogue = content
                image_prompt = f"{character.name}, {character.base_appearance}, conversation scene"
            
            # 使用一致性管理器增强图像提示词
            if image_prompt:
                image_prompt = self.consistency_manager.generate_enhanced_prompt(image_prompt, dialogue)
            
            # 更新对话历史
            self.conversation_history.append({"role": "user", "content": user_input})
            self.conversation_history.append({"role": "assistant", "content": dialogue})
            
            return dialogue, image_prompt
            
        except Exception as e:
            error_msg = f"OpenAI API Error: {e}"
            print(error_msg)  # 也在控制台输出错误
            if hasattr(st, 'error'):
                st.error(error_msg)
            return "Sorry, I can't respond right now. Please check the OpenAI API configuration.", ""
    
    def generate_image(self, prompt: str, generation_type: str = "High Quality") -> Optional[Image.Image]:
        """Generate an image"""
        if not prompt:
            return None
        
        try:
            # 获取预设参数
            params = copy.copy(PRESET_PARAMS.get(generation_type, PRESET_PARAMS["High Quality"]))
            params.prompt = prompt
            params.negative_prompt = self.consistency_manager.get_negative_prompt()
            
            # 记录发送给SD的提示词
            print(f"\n🎨 === 图像生成提示词记录 ===")
            print(f"正面提示词: {params.prompt}")
            print(f"负面提示词: {params.negative_prompt}")
            print(f"生成参数: {params.width}x{params.height}, steps={params.steps}, cfg={params.cfg_scale}")
            print(f"=== 提示词记录结束 ===\n")
            
            # 保存到日志文件
            with open("prompt_log.txt", "a", encoding="utf-8") as f:
                from datetime import datetime
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                f.write(f"\n[{timestamp}] === 图像生成提示词 ===\n")
                f.write(f"正面提示词: {params.prompt}\n")
                f.write(f"负面提示词: {params.negative_prompt}\n")
                f.write(f"生成参数: {params.width}x{params.height}, steps={params.steps}, cfg={params.cfg_scale}\n")
                f.write(f"=== 记录结束 ===\n\n")
            
            # 生成图像
            image = self.sd_client.generate_image(params)
            return image
            
        except Exception as e:
            error_msg = f"Image Generation Error: {e}"
            print(error_msg)  # 在控制台输出错误
            if hasattr(st, 'error'):
                st.error(error_msg)
            return None
    
    def set_sd_provider(self, provider: SDProvider):
        """切换SD服务提供商"""
        self.sd_client = SDAPIClient(provider)
    
    def get_available_models(self) -> List[str]:
        """获取可用的SD模型列表"""
        return self.sd_client.get_available_models()
    
    def get_current_model(self) -> Optional[str]:
        """获取当前使用的模型"""
        return self.sd_client.get_current_model()
    
    def switch_model(self, model_name: str) -> bool:
        """切换SD模型"""
        return self.sd_client.set_model(model_name)

# Streamlit UI
def main():
    st.set_page_config(page_title="AI RPG Chat + Image Generation", layout="wide")
    
    st.title("🎭 AI Role-Playing Chat + 🎨 Real-time Image Generation")
    st.markdown("Engage in immersive role-playing conversations with an AI, with a corresponding scene image generated for each reply!")
    
    # 初始化bot
    if "bot" not in st.session_state:
        st.session_state.bot = RolePlayImageBot()
        st.session_state.messages = []
        st.session_state.images = []
        
        # 自动获取SD模型信息（如果是本地WebUI）
        try:
            if (st.session_state.bot.sd_client.provider == SDProvider.LOCAL_WEBUI and 
                st.session_state.bot.sd_client.test_connection()):
                models = st.session_state.bot.get_available_models()
                current_model = st.session_state.bot.get_current_model()
                if models:
                    st.session_state.available_models = models
                    st.session_state.current_model = current_model
        except Exception as e:
            print(f"初始化时获取模型信息失败: {e}")
    
    # 侧边栏配置
    with st.sidebar:
        st.header("🎮 Character Settings")
        
        # 预设角色选择
        preset_names = ["Custom"] + list(PRESET_CHARACTERS.keys())
        preset_choice = st.selectbox("Choose a Preset Character", preset_names)
        
        if preset_choice != "Custom":
            selected_character = PRESET_CHARACTERS[preset_choice]
            character_name = selected_character.name
            character_desc = selected_character.base_appearance
            character_clothing = selected_character.clothing
            character_personality = selected_character.personality
        else:
            character_name = st.text_input("Character Name", value="Elara")
            character_desc = st.text_area(
                "Character Appearance", 
                value="A young elf mage with long silver hair, green eyes, and fair skin",
                height=80
            )
            character_clothing = st.text_area(
                "Clothing Description",
                value="A dark blue magic robe with a golden belt and magic gem decorations",
                height=60
            )
            character_personality = st.text_area(
                "Personality Traits",
                value="Intelligent, wise, gentle, and kind, with a passion for magic",
                height=60
            )
        
        scene_setting = st.text_area(
            "Scene Setting",
            value="A library in a magical academy, a mysterious space filled with ancient books and magical artifacts",
            height=80
        )
        
        # 一致性级别设置
        consistency_levels = {
            "Strict": ConsistencyLevel.STRICT,
            "Moderate": ConsistencyLevel.MODERATE, 
            "Flexible": ConsistencyLevel.FLEXIBLE
        }
        consistency_choice = st.selectbox("Consistency Level", list(consistency_levels.keys()), index=1)
        
        if st.button("🎯 Initialize Character", type="primary"):
            if preset_choice != "Custom":
                character_profile = PRESET_CHARACTERS[preset_choice]
            else:
                character_profile = CharacterProfile(
                    name=character_name,
                    base_appearance=character_desc,
                    clothing=character_clothing,
                    accessories="",
                    personality=character_personality,
                    style_keywords=["anime style", "high quality", "detailed"],
                    unique_features=[character_desc]
                )
            
            # 设置一致性级别
            st.session_state.bot.consistency_manager.consistency_level = consistency_levels[consistency_choice]
            
            # 初始化角色
            st.session_state.bot.initialize_character(character_profile, scene_setting)
            st.session_state.messages = []
            st.session_state.images = []
            st.success(f"Character {character_name} initialized!")
        
        st.markdown("---")
        st.header("⚙️ API Configuration")
        
        # SD提供商选择
        sd_providers = {
            "Local WebUI": SDProvider.LOCAL_WEBUI,
            "Hugging Face": SDProvider.HUGGINGFACE,
            "Replicate": SDProvider.REPLICATE,
            "OpenAI DALL-E": SDProvider.OPENAI_DALLE
        }
        
        provider_choice = st.selectbox("Image Generation Service", list(sd_providers.keys()))
        
        if st.button("🔄 Switch Service"):
            st.session_state.bot.set_sd_provider(sd_providers[provider_choice])
            st.success(f"Switched to {provider_choice}")
        
        # 模型选择 (仅限本地WebUI)
        if provider_choice == "Local WebUI":
            st.markdown("### 🎭 SD Model Selection")
            
            # 获取可用模型列表
            if st.button("🔄 Refresh Models"):
                if st.session_state.bot.sd_client.test_connection():
                    models = st.session_state.bot.get_available_models()
                    if models:
                        st.session_state.available_models = models
                        current_model = st.session_state.bot.get_current_model()
                        st.session_state.current_model = current_model
                        st.success(f"Found {len(models)} models")
                    else:
                        st.error("No models found")
                else:
                    st.error("Cannot connect to SD WebUI")
            
            # 模型选择下拉框
            if hasattr(st.session_state, 'available_models') and st.session_state.available_models:
                current_model = getattr(st.session_state, 'current_model', None)
                current_index = 0
                if current_model and current_model in st.session_state.available_models:
                    current_index = st.session_state.available_models.index(current_model)
                
                selected_model = st.selectbox(
                    "Select SD Model", 
                    st.session_state.available_models,
                    index=current_index,
                    key="model_selector"
                )
                
                # 显示当前模型
                if current_model:
                    st.info(f"Current model: {current_model}")
                
                # 切换模型按钮
                if st.button("🎯 Switch Model", type="primary"):
                    with st.spinner(f"Switching to {selected_model}..."):
                        if st.session_state.bot.switch_model(selected_model):
                            st.session_state.current_model = selected_model
                            st.success(f"Successfully switched to: {selected_model}")
                            st.rerun()  # 刷新界面以显示新的当前模型
                        else:
                            st.error("Failed to switch model")
            else:
                st.info("Click 'Refresh Models' to load available models")
        
        # 连接测试
        if st.button("🔍 Test Connection"):
            with st.spinner("Testing connection..."):
                if st.session_state.bot.sd_client.test_connection():
                    st.success("Connection successful!")
                    
                    # 如果是本地WebUI，自动获取模型信息
                    if st.session_state.bot.sd_client.provider == SDProvider.LOCAL_WEBUI:
                        models = st.session_state.bot.get_available_models()
                        current_model = st.session_state.bot.get_current_model()
                        
                        if models:
                            st.session_state.available_models = models
                            st.session_state.current_model = current_model
                            st.info(f"Found {len(models)} models | Current: {current_model}")
                        else:
                            st.warning("No available models found")
                else:
                    st.error("Connection failed, please check configuration")
                    if st.session_state.bot.sd_client.provider == SDProvider.LOCAL_WEBUI:
                        st.error("Please ensure SD WebUI is running with the --api flag")
        
        # 生成质量设置
        quality_choice = st.selectbox("Generation Quality", list(PRESET_PARAMS.keys()), index=0)
        st.session_state.generation_quality = quality_choice
        
        st.info(f"""
        Currently using: {provider_choice}
        
        API keys to configure (in .env file):
        ```
        GEMINI_API_KEY=your_gemini_key
        OPENAI_API_KEY=your_openai_key
        HUGGINGFACE_API_KEY=your_hf_key
        REPLICATE_API_TOKEN=your_replicate_key
        ```
        
        Local SD WebUI URL: http://127.0.0.1:7860
        """)
        
        # 显示当前角色信息
        if st.session_state.bot.consistency_manager.character_profile:
            char = st.session_state.bot.consistency_manager.character_profile
            st.markdown("---")
            st.header("🎭 Current Character")
            st.write(f"**Name**: {char.name}")
            st.write(f"**Appearance**: {char.base_appearance}")
            if char.clothing:
                st.write(f"**Clothing**: {char.clothing}")
            if char.personality:
                st.write(f"**Personality**: {char.personality}")
    
    # 主对话界面
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("💬 Dialogue")
        
        # 显示对话历史
        for i, message in enumerate(st.session_state.messages):
            if message["role"] == "user":
                with st.chat_message("user"):
                    st.write(message["content"])
            else:
                with st.chat_message("assistant"):
                    st.write(message["content"])
        
        # 用户输入
        user_input = st.chat_input("Say something...")
        
        if user_input:
            # 显示用户消息
            with st.chat_message("user"):
                st.write(user_input)
            
            # 生成AI回复和图像
            with st.spinner("AI is thinking and drawing..."):
                dialogue, image_prompt = st.session_state.bot.generate_dual_response(user_input)
                
                # 显示AI回复
                with st.chat_message("assistant"):
                    st.write(dialogue)
                
                # 生成图像
                if image_prompt:
                    generation_quality = getattr(st.session_state, 'generation_quality', 'High Quality')
                    image = st.session_state.bot.generate_image(image_prompt, generation_quality)
                    if image:
                        st.session_state.images.append({
                            "image": image,
                            "prompt": image_prompt,
                            "dialogue": dialogue
                        })
                    else:
                        st.warning("Image generation failed. Please check API configuration.")
            
            # 更新消息历史
            st.session_state.messages.append({"role": "user", "content": user_input})
            st.session_state.messages.append({"role": "assistant", "content": dialogue})
            
            st.rerun()
    
    with col2:
        st.subheader("🖼️ Scene Image")
        
        if st.session_state.images:
            # 显示最新图像
            latest_image = st.session_state.images[-1]
            st.image(latest_image["image"], caption="Current Scene", width="stretch")
            
            with st.expander("🎨 View Image Prompt"):
                st.code(latest_image["prompt"])
            
            # 显示提示词日志
            if os.path.exists("prompt_log.txt"):
                with st.expander("📝 Recent Prompt History"):
                    try:
                        with open("prompt_log.txt", "r", encoding="utf-8") as f:
                            content = f.read()
                            # 显示最后3次生成的提示词
                            logs = content.split("=== 图像生成提示词 ===")[-4:-1]  # 最近3次
                            for i, log in enumerate(reversed(logs)):
                                if log.strip():
                                    st.text_area(f"Prompt #{len(logs)-i}", log.strip(), height=100)
                    except Exception as e:
                        st.error(f"无法读取提示词日志: {e}")
            
            # 图像历史
            if len(st.session_state.images) > 1:
                st.subheader("📸 Scene History")
                for i, img_data in enumerate(reversed(st.session_state.images[:-1])):
                    if i < 3:  # 只显示最近3张
                        st.image(img_data["image"], caption=f"Scene {len(st.session_state.images)-i-1}", width=200)
        else:
            st.info("After the conversation starts, the generated scene images will be displayed here.")

if __name__ == "__main__":
    main()
