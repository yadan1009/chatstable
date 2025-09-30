#!/bin/bash

# 设置颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}🎭 AI角色扮演对话+文生图系统 - 一键启动${NC}"
echo "================================================"
echo

# 检查依赖
echo -e "${BLUE}📋 检查系统依赖...${NC}"

if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ 未找到Python，请先安装Python 3.10+${NC}"
    exit 1
fi

if ! command -v git &> /dev/null; then
    echo -e "${RED}❌ 未找到Git，请先安装Git${NC}"
    exit 1
fi

# 检查配置文件
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}⚠️  .env配置文件不存在${NC}"
    if [ -f "temp_env.txt" ]; then
        echo -e "${BLUE}📝 从temp_env.txt创建.env文件...${NC}"
        cp temp_env.txt .env
        echo -e "${GREEN}✅ .env文件已创建${NC}"
    else
        echo -e "${RED}❌ 请先创建.env配置文件${NC}"
        exit 1
    fi
fi

# 检查SD WebUI是否已在运行
echo -e "${BLUE}🔍 检查SD WebUI状态...${NC}"
if netstat -an 2>/dev/null | grep -q ":7860.*LISTEN"; then
    echo -e "${GREEN}✅ SD WebUI已在运行 (端口7860)${NC}"
    start_main=true
else
    start_main=false
fi

if [ "$start_main" = false ]; then
    echo -e "${BLUE}🚀 启动Stable Diffusion WebUI...${NC}"
    echo -e "${BLUE}📍 位置: stable-diffusion-webui${NC}"
    echo -e "${YELLOW}⏳ 这可能需要几分钟时间，请稍等...${NC}"
    echo

    # 检查启动脚本
    if [ -f "stable-diffusion-webui/webui.sh" ]; then
        cd stable-diffusion-webui
        
        # 在后台启动SD WebUI
        nohup ./webui.sh > ../sd_webui.log 2>&1 &
        SD_PID=$!
        echo -e "${BLUE}SD WebUI进程ID: $SD_PID${NC}"
        
        cd ..
        
        echo -e "${BLUE}🔄 等待SD WebUI启动完成...${NC}"
        
        # 等待端口开始监听
        for i in {1..48}; do  # 等待最多4分钟
            sleep 5
            if netstat -an 2>/dev/null | grep -q ":7860.*LISTEN"; then
                echo -e "${GREEN}✅ SD WebUI启动成功！${NC}"
                break
            fi
            echo "等待中... ($i/48)"
            
            if [ $i -eq 48 ]; then
                echo -e "${RED}❌ SD WebUI启动超时${NC}"
                echo "请检查sd_webui.log文件查看错误信息"
                exit 1
            fi
        done
        
        # 等待API就绪
        echo -e "${BLUE}🔄 等待SD WebUI API就绪...${NC}"
        sleep 15
        
        # 测试API
        if curl -s -f "http://127.0.0.1:7860" > /dev/null 2>&1; then
            echo -e "${GREEN}✅ SD WebUI API就绪${NC}"
        else
            echo -e "${YELLOW}⚠️  SD WebUI启动中，继续等待...${NC}"
            sleep 10
        fi
    else
        echo -e "${RED}❌ 找不到stable-diffusion-webui/webui.sh${NC}"
        exit 1
    fi
fi

echo
echo -e "${BLUE}🎮 启动主程序...${NC}"
echo -e "${GREEN}🌐 程序将在浏览器中打开: http://localhost:8501${NC}"
echo
echo -e "${YELLOW}💡 使用说明:${NC}"
echo "  1. 在侧边栏配置角色和场景"
echo "  2. 点击\"🔍 Test Connection\"测试SD连接"
echo "  3. 初始化角色后即可开始对话"
echo "  4. 每条对话都会生成对应的场景图像"
echo
echo -e "${BLUE}📝 提示词将在控制台显示并保存到prompt_log.txt${NC}"
echo
echo -e "${YELLOW}按 Ctrl+C 可停止程序${NC}"
echo

# 启动主程序
python3 run.py

echo
echo -e "${GREEN}👋 程序已退出${NC}"