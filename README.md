# 🎭 AI Role-Playing Chat + 🎨 Real-time Text-to-Image System

[English](#english) | [中文](#中文)

---

## English

This is an innovative AI system that combines immersive role-playing conversations with real-time scene image generation, creating a truly interactive storytelling experience!

### ✨ Key Features

- **🎭 Intelligent Role-Playing**: Engage in conversations with AI characters that respond based on their unique personality and background
- **🎨 Real-time Image Generation**: Automatically generate corresponding scene images for each dialogue exchange
- **🔄 Advanced Model Switching**: Easy switching between different Stable Diffusion models (Anything v5, RealisticVision, etc.)
- **🎯 Smart Prompt System**: Optimized tag-based prompt generation for better SD results
- **⚡ Consistency Management**: Powerful system ensuring character appearance and scene coherence throughout conversations
- **🌐 Multi-API Support**: Supports various services (Local SD WebUI, Hugging Face, Replicate, DALL-E)
- **👥 Preset Characters**: Multiple professionally designed character templates
- **⚙️ Flexible Configuration**: Adjustable consistency levels and generation quality settings

### 🚀 Core Technical Features

#### Advanced Prompt Engineering
- **Tag-Based Format**: Uses comma-separated tags instead of sentences for better SD understanding
- **Structured Output**: Clear separation of character identity, actions, expressions, and environment
- **Action Isolation**: Specific pose/action tags to ensure accurate image generation
- **Expression Clarity**: Separate facial expression tags for precise emotional rendering

#### Character Consistency System
- **Profile Management**: Detailed character appearance, clothing, and personality tracking
- **Style Hashing**: Unique style identifiers for visual consistency
- **Scene Context**: Intelligent dialogue analysis for dynamic scene updates
- **Multi-level Control**: Strict/Moderate/Flexible consistency modes

#### Model Management
- **Real-time Switching**: Switch between SD models without restarting
- **Model Detection**: Automatic detection of available models in SD WebUI
- **Quality Presets**: Pre-configured generation settings for different use cases

### 📦 Installation & Setup

#### Requirements
- Python 3.8+
- Git
- (Optional) Local Stable Diffusion WebUI

#### Quick Start
1. **Clone and Install**:
   ```bash
   git clone git@github.com:yadan1009/chatstable.git
   cd chatstable
   pip install -r requirements.txt
   ```

2. **Configure APIs**:
   ```bash
   cp config_template.env .env
   # Edit .env with your API keys
   ```

3. **One-Click Launch**:
   ```bash
   # Windows
   快速启动.bat
   
   # Linux/Mac
   ./start_all.sh
   ```

#### Manual Setup

1. **Install Dependencies**:
```bash
pip install -r requirements.txt
```

2. **API Configuration** - Create `.env` file:
```env
   # Required: AI Conversation
GEMINI_API_KEY=your_gemini_api_key_here
OPENAI_API_KEY=your_openai_api_key_here

   # Image Generation (choose one or more)
   SD_API_URL=http://127.0.0.1:7860
   HUGGINGFACE_API_KEY=your_huggingface_key
   REPLICATE_API_TOKEN=your_replicate_token
   ```

3. **Stable Diffusion WebUI** (Recommended):
   ```bash
   # Download AUTOMATIC1111 WebUI
   git clone https://github.com/AUTOMATIC1111/stable-diffusion-webui.git
   
   # Launch with API enabled
   cd stable-diffusion-webui
    ./webui.sh --api --listen
    ```

4. **Start Application**:
```bash
python run.py
```

### 🎮 Usage Guide

#### Getting Started
1. **Character Setup**: Choose a preset character or create custom one
2. **Scene Setting**: Define the initial environment
3. **API Configuration**: Select and test your image generation service
4. **Model Selection**: (For Local WebUI) Choose your preferred SD model
5. **Start Chatting**: Begin your interactive story!

#### Model Switching (Local WebUI)
1. Select "Local WebUI" as image service
2. Click "🔄 Refresh Models" to load available models
3. Choose your preferred model (e.g., Anything v5 for anime style)
4. Click "🎯 Switch Model" to apply changes

#### Preset Characters
- **🧝‍♀️ Elara**: Elegant elf mage with silver hair and magical abilities
- **⚔️ Yuki**: Brave samurai warrior with traditional Japanese aesthetics  
- **🎀 Emma**: Modern schoolgirl with cheerful personality

### 🔧 Troubleshooting

#### Connection Issues
- **SD WebUI**: Ensure launched with `--api` flag and accessible at localhost:7860
- **Gemini API**: Verify API key validity and quota
- **Model Loading**: SD model switching may take 10-30 seconds

#### Image Quality Issues
- Try different SD models (Anything v5 for anime, RealisticVision for photorealistic)
- Adjust generation quality settings
- Check prompt logs in `prompt_log.txt`

### 📁 Project Structure
```
chatstable/
├── main.py                 # Main Streamlit application
├── consistency_manager.py  # Character consistency system
├── sd_api_client.py        # Image generation API client
├── run.py                  # Application launcher
├── start_all.bat          # Windows one-click launcher
├── start_all.sh           # Linux/Mac launcher
├── 快速启动.bat           # Chinese Windows launcher
├── requirements.txt       # Python dependencies
├── config_template.env    # Configuration template
└── stable-diffusion-webui/ # SD WebUI (if using local)
```

---

## 中文

这是一个创新的AI系统，结合沉浸式角色扮演对话和实时场景图像生成，创造真正的互动故事体验！

### ✨ 核心功能

- **🎭 智能角色扮演**: 与具有独特个性和背景的AI角色进行对话
- **🎨 实时图像生成**: 为每次对话自动生成对应的场景图像
- **🔄 高级模型切换**: 轻松切换不同的Stable Diffusion模型（Anything v5、RealisticVision等）
- **🎯 智能提示词系统**: 优化的标签化提示词生成，获得更好的SD效果
- **⚡ 一致性管理**: 强大的系统确保角色外观和场景在对话过程中保持连贯
- **🌐 多API支持**: 支持多种服务（本地SD WebUI、Hugging Face、Replicate、DALL-E）
- **👥 预设角色**: 多个专业设计的角色模板
- **⚙️ 灵活配置**: 可调节的一致性级别和生成质量设置

### 🚀 核心技术特性

#### 先进的提示词工程
- **标签化格式**: 使用逗号分隔的标签而非句子，提高SD理解度
- **结构化输出**: 清晰分离角色身份、动作、表情和环境
- **动作隔离**: 特定的姿势/动作标签确保准确的图像生成
- **表情清晰**: 独立的面部表情标签实现精确的情感渲染

#### 角色一致性系统
- **档案管理**: 详细跟踪角色外观、服装和个性
- **风格哈希**: 为视觉一致性生成独特的风格标识符
- **场景上下文**: 智能对话分析实现动态场景更新
- **多级控制**: 严格/适中/灵活一致性模式

#### 模型管理
- **实时切换**: 无需重启即可切换SD模型
- **模型检测**: 自动检测SD WebUI中的可用模型
- **质量预设**: 针对不同用例的预配置生成设置

### 📦 安装和设置

#### 系统要求
- Python 3.8+
- Git
- （可选）本地Stable Diffusion WebUI

#### 快速开始
1. **克隆和安装**:
   ```bash
   git clone git@github.com:yadan1009/chatstable.git
   cd chatstable
   pip install -r requirements.txt
   ```

2. **配置API**:
   ```bash
   cp config_template.env .env
   # 编辑.env文件，填入你的API密钥
   ```

3. **一键启动**:
   ```bash
   # Windows
   快速启动.bat
   
   # Linux/Mac
   ./start_all.sh
   ```

#### 手动设置

1. **安装依赖**:
   ```bash
   pip install -r requirements.txt
   ```

2. **API配置** - 创建`.env`文件:
   ```env
   # 必需：AI对话
   GEMINI_API_KEY=你的gemini_api_密钥
   OPENAI_API_KEY=你的openai_api_密钥
   
   # 图像生成（选择一个或多个）
   SD_API_URL=http://127.0.0.1:7860
   HUGGINGFACE_API_KEY=你的huggingface_密钥
   REPLICATE_API_TOKEN=你的replicate_令牌
   ```

3. **Stable Diffusion WebUI**（推荐）:
   ```bash
   # 下载AUTOMATIC1111 WebUI
   git clone https://github.com/AUTOMATIC1111/stable-diffusion-webui.git
   
   # 启动并开启API
   cd stable-diffusion-webui
   ./webui.sh --api --listen
   ```

4. **启动应用**:
   ```bash
   python run.py
   ```

### 🎮 使用指南

#### 入门步骤
1. **角色设置**: 选择预设角色或创建自定义角色
2. **场景设定**: 定义初始环境
3. **API配置**: 选择并测试你的图像生成服务
4. **模型选择**: （本地WebUI）选择你偏好的SD模型
5. **开始对话**: 开始你的互动故事！

#### 模型切换（本地WebUI）
1. 选择"Local WebUI"作为图像服务
2. 点击"🔄 Refresh Models"加载可用模型
3. 选择你偏好的模型（如Anything v5用于动漫风格）
4. 点击"🎯 Switch Model"应用更改

#### 预设角色
- **🧝‍♀️ Elara**: 优雅的精灵法师，银发绿眼，拥有魔法能力
- **⚔️ Yuki**: 勇敢的武士少女，传统日式美学
- **🎀 Emma**: 现代学生妹，性格开朗活泼

### 🔧 故障排除

#### 连接问题
- **SD WebUI**: 确保使用`--api`标志启动，并可在localhost:7860访问
- **Gemini API**: 验证API密钥有效性和配额
- **模型加载**: SD模型切换可能需要10-30秒

#### 图像质量问题
- 尝试不同的SD模型（Anything v5用于动漫，RealisticVision用于写实）
- 调整生成质量设置
- 检查`prompt_log.txt`中的提示词日志

### 📁 项目结构
```
chatstable/
├── main.py                 # 主Streamlit应用
├── consistency_manager.py  # 角色一致性系统
├── sd_api_client.py        # 图像生成API客户端
├── run.py                  # 应用启动器
├── start_all.bat          # Windows一键启动器
├── start_all.sh           # Linux/Mac启动器
├── 快速启动.bat           # 中文Windows启动器
├── requirements.txt       # Python依赖
├── config_template.env    # 配置模板
└── stable-diffusion-webui/ # SD WebUI（如果使用本地）
```

### 🎨 使用示例

#### 对话样例

**用户**: "Hello, Elara, are there any interesting magic books in the library today?"

**AI角色**: "Hello! I just found an ancient tome about light magic. Its pages are still glowing with a faint golden light. Would you like to take a look together?"

**生成图像**: 精灵法师Elara在图书馆中阅读发光魔法书的场景

#### 场景连续性
随着对话的进行，场景自然变化：
- 图书馆 → 魔法实验室 → 花园 → 宿舍...
- 白天 → 黄昏 → 夜晚...
- 但角色外观保持一致

### 📄 许可证

MIT License

### 🤝 贡献

欢迎提交Issues和Pull Requests！

GitHub仓库：[https://github.com/yadan1009/chatstable](https://github.com/yadan1009/chatstable)

---

**享受与AI角色的沉浸式对话体验！🎭✨**

### 🆕 最新更新

- **v2.1**: 添加SD模型切换功能
- **v2.0**: 重构提示词生成系统，使用标签化格式
- **v1.5**: 改进角色一致性管理
- **v1.0**: 初始版本发布

### 🔮 未来发展

- [ ] 语音对话支持
- [ ] 3D角色模型生成
- [ ] 多角色场景
- [ ] 故事分支系统
- [ ] 用户自定义训练
- [ ] 移动端适配

### 📞 支持

如果你遇到问题，可以：
1. 查看控制台输出的错误信息
2. 检查`prompt_log.txt`中的提示词日志
3. 在[GitHub Issues](https://github.com/yadan1009/chatstable/issues)中报告问题
4. 查看[SD_SETUP_GUIDE.md](SD_SETUP_GUIDE.md)获取Stable Diffusion配置帮助

---

**让AI角色陪伴你的每一次对话！** 🎭✨