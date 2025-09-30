# 🎨 Stable Diffusion WebUI 本地配置指南

本指南将帮助你配置本地 Stable Diffusion WebUI，以便与 AI 角色扮演对话系统完美配合。

## 📋 系统要求

### 最低要求
- **GPU**: NVIDIA GTX 1060 6GB 或更高（推荐 RTX 3060 12GB+）
- **内存**: 16GB RAM（推荐 32GB+）
- **存储**: 至少 20GB 可用空间
- **系统**: Windows 10/11, Linux, macOS

### 推荐配置
- **GPU**: RTX 4070 或更高
- **内存**: 32GB+ RAM
- **存储**: SSD 硬盘，50GB+ 可用空间

## 🚀 安装步骤

### 步骤1：安装 AUTOMATIC1111 WebUI

#### Windows 用户
1. 安装 Python 3.10.6（重要：版本要匹配）
   ```bash
   # 从 python.org 下载并安装
   ```

2. 安装 Git
   ```bash
   # 从 git-scm.com 下载并安装
   ```

3. 克隆 WebUI 仓库
   ```bash
   git clone https://github.com/AUTOMATIC1111/stable-diffusion-webui.git
   cd stable-diffusion-webui
   ```

4. 首次运行（会自动下载依赖）
   ```bash
   ./webui-user.bat
   ```

#### Linux/macOS 用户
1. 安装依赖
   ```bash
   # Ubuntu/Debian
   sudo apt update
   sudo apt install python3 python3-pip python3-venv git
   
   # macOS
   brew install python git
   ```

2. 克隆并运行
   ```bash
   git clone https://github.com/AUTOMATIC1111/stable-diffusion-webui.git
   cd stable-diffusion-webui
   ./webui.sh
   ```

### 步骤2：下载基础模型

1. 创建模型目录
   ```bash
   mkdir -p models/Stable-diffusion
   ```

2. 下载推荐模型（选择一个）：

   **SDXL Base 1.0（推荐，高质量）**
   ```
   下载地址: https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0
   文件名: sd_xl_base_1.0.safetensors
   大小: ~6.9GB
   ```

   **SD 1.5（较小，兼容性好）**
   ```
   下载地址: https://huggingface.co/runwayml/stable-diffusion-v1-5
   文件名: v1-5-pruned-emaonly.safetensors
   大小: ~4.2GB
   ```

3. 将模型文件放入 `models/Stable-diffusion/` 目录

### 步骤3：配置 API 访问

1. 编辑启动脚本，启用 API 功能：

   **Windows (`webui-user.bat`)**
   ```batch
   @echo off
   
   set PYTHON=
   set GIT=
   set VENV_DIR=
   set COMMANDLINE_ARGS=--api --listen
   
   call webui.bat
   ```

   **Linux/macOS (`webui-user.sh`)**
   ```bash
   #!/bin/bash
   
   export COMMANDLINE_ARGS="--api --listen"
   
   ./webui.sh
   ```

2. 重要参数说明：
   - `--api`: 启用 API 接口
   - `--listen`: 允许外部访问（可选）
   - `--port 7860`: 指定端口（默认 7860）
   - `--no-half`: 如果遇到显存问题可添加

## 🔧 高级配置

### 性能优化

1. **显存优化（适用于显存不足的情况）**
   ```bash
   --commandline_args="--api --medvram"          # 中等显存优化
   --commandline_args="--api --lowvram"          # 低显存优化
   --commandline_args="--api --xformers"         # 使用 xformers 加速
   ```

2. **CPU 模式（没有独立显卡）**
   ```bash
   --commandline_args="--api --skip-torch-cuda-test --precision full --no-half --use-cpu all"
   ```

### 推荐插件

1. **ControlNet**（精确控制生成）
   ```
   Extensions -> Install from URL
   URL: https://github.com/Mikubill/sd-webui-controlnet
   ```

2. **动态提示词**
   ```
   Extensions -> Install from URL  
   URL: https://github.com/adieyal/sd-dynamic-prompts
   ```

## 🎯 针对角色扮演优化

### 推荐模型

1. **Anime/角色向模型**
   - **Anything V5**: 适合生成动漫风格角色
   - **AbyssOrangeMix**: 高质量动漫模型
   - **ChilloutMix**: 真实+动漫混合风格

2. **写实向模型**
   - **Realistic Vision**: 高质量写实人物
   - **DreamShaper**: 平衡的通用模型

### VAE 模型（可选，提升图像质量）
```
推荐下载: sd-vae-ft-mse-original.safetensors
放置位置: models/VAE/
```

### Embedding 和 LoRA（角色一致性增强）
- **位置**: `embeddings/` 和 `models/Lora/`
- **作用**: 帮助保持特定角色的外观一致性

## 🔍 连接测试

### 验证安装

1. 启动 WebUI
   ```bash
   # 确保包含 --api 参数
   ./webui.sh --api
   ```

2. 检查API是否可用
   ```bash
   # 浏览器访问
   http://127.0.0.1:7860
   
   # 测试API端点
   curl http://127.0.0.1:7860/sdapi/v1/options
   ```

3. 在角色扮演程序中测试
   - 启动程序：`python run.py`
   - 选择"本地 WebUI"
   - 点击"测试连接"
   - 应该显示"连接成功"和可用模型列表

## 🛠️ 故障排除

### 常见问题

1. **连接失败**
   ```
   问题: 无法连接到 http://127.0.0.1:7860
   解决: 
   - 确保 WebUI 启动时包含 --api 参数
   - 检查防火墙设置
   - 确认端口 7860 未被占用
   ```

2. **显存不足**
   ```
   问题: CUDA out of memory
   解决:
   - 添加 --medvram 或 --lowvram 参数
   - 降低生成分辨率（512x512）
   - 减少批处理大小
   ```

3. **模型加载失败**
   ```
   问题: 模型无法加载
   解决:
   - 检查模型文件完整性
   - 确认文件格式（推荐 .safetensors）
   - 检查文件权限
   ```

4. **生成速度慢**
   ```
   优化建议:
   - 安装 xformers: pip install xformers
   - 使用 SDXL Turbo 等快速模型
   - 降低采样步数（20-30步）
   ```

### 日志检查

1. **WebUI 日志**
   ```bash
   # 查看 WebUI 启动日志
   tail -f webui.log
   ```

2. **角色扮演程序日志**
   ```bash
   # 运行时会在控制台显示详细错误信息
   python run.py
   ```

## 🎨 使用技巧

### 提示词优化

1. **角色一致性关键词**
   ```
   same character, consistent appearance, character sheet
   ```

2. **质量增强词**
   ```
   masterpiece, best quality, ultra detailed, professional illustration
   ```

3. **负面提示词**
   ```
   low quality, bad anatomy, bad hands, bad face, blurry, distorted
   ```

### 模型选择建议

- **对话式角色**: 选择 Anime/动漫风格模型
- **写实场景**: 选择 Realistic 模型
- **混合风格**: 使用 ChilloutMix 类似的混合模型

## 📞 技术支持

如果遇到问题：

1. 查看 [AUTOMATIC1111 官方文档](https://github.com/AUTOMATIC1111/stable-diffusion-webui)
2. 检查 [故障排除页面](https://github.com/AUTOMATIC1111/stable-diffusion-webui/wiki/Troubleshooting)
3. 确保使用最新版本的 WebUI 和本程序

---

🎉 配置完成后，你就可以享受流畅的 AI 角色扮演对话+实时图像生成体验了！