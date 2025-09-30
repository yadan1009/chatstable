#!/usr/bin/env python3
"""
演示脚本 - 展示核心功能（无图像生成）
"""
import json
from consistency_manager import (
    ConsistencyManager, CharacterProfile, ConsistencyLevel, PRESET_CHARACTERS
)

def demo_consistency_manager():
    """演示一致性管理器功能"""
    print("🎭 Consistency Manager Demo")
    print("=" * 50)
    
    # 创建一致性管理器
    manager = ConsistencyManager(ConsistencyLevel.MODERATE)
    
    # 使用预设角色
    character = PRESET_CHARACTERS["Elf Mage"]
    manager.set_character(character)
    
    print(f"Character: {character.name}")
    print(f"Appearance: {character.base_appearance}")
    print(f"Clothing: {character.clothing}")
    print(f"Personality: {character.personality}")
    print()
    
    # 设置场景
    manager.scene_context.location = "Magic Academy Library"
    manager.scene_context.time_of_day = "Evening"
    manager.scene_context.mood = "Mysterious"
    
    # 模拟对话和提示词生成
    dialogues = [
        "Hello, I'd like to learn some basic light magic.",
        "This magic book looks very old, can you tell me its history?",
        "Let's go to the garden outside to practice magic.",
        "Casting spells under the night sky must be wonderful."
    ]
    
    print("🎨 Scene Evolution:")
    print("-" * 30)
    
    for i, dialogue in enumerate(dialogues, 1):
        print(f"\nRound {i} of dialogue:")
        print(f"User: {dialogue}")
        
        # 生成增强提示词
        base_prompt = f"{character.name} in magical scene, fantasy illustration"
        enhanced_prompt = manager.generate_enhanced_prompt(base_prompt, dialogue)
        
        print(f"Enhanced prompt: {enhanced_prompt[:100]}...")
        
        # 显示场景状态
        print(f"Current scene: {manager.scene_context.location}")
        if manager.scene_context.time_of_day:
            print(f"Time: {manager.scene_context.time_of_day}")
        if manager.scene_context.mood:
            print(f"Mood: {manager.scene_context.mood}")

def demo_character_profiles():
    """演示角色档案系统"""
    print("\n\n🎮 Preset Characters Showcase")
    print("=" * 50)
    
    for name, character in PRESET_CHARACTERS.items():
        print(f"\n[{name}]")
        print(f"Name: {character.name}")
        print(f"Appearance: {character.base_appearance}")
        print(f"Clothing: {character.clothing}")
        print(f"Personality: {character.personality}")
        print(f"Unique Features: {', '.join(character.unique_features)}")
        print(f"Art Style: {', '.join(character.style_keywords)}")

def demo_prompt_engineering():
    """演示提示词工程"""
    print("\n\n⚡ Prompt Engineering Demo")
    print("=" * 50)
    
    manager = ConsistencyManager(ConsistencyLevel.STRICT)
    character = PRESET_CHARACTERS["Samurai Girl"]
    manager.set_character(character)
    
    # 设置复杂场景
    manager.scene_context.location = "Ancient courtyard with cherry blossoms"
    manager.scene_context.time_of_day = "Dusk"
    manager.scene_context.weather = "Breeze"
    manager.scene_context.mood = "Serene"
    manager.scene_context.lighting = "Warm sunset light"
    
    base_prompt = "samurai girl practicing sword techniques"
    enhanced_prompt = manager.generate_enhanced_prompt(base_prompt, "I am practicing my swordsmanship")
    
    print("Base prompt:")
    print(base_prompt)
    print("\nEnhanced prompt:")
    print(enhanced_prompt)
    
    print("\nNegative prompt:")
    print(manager.get_negative_prompt())

def demo_consistency_levels():
    """演示不同一致性级别"""
    print("\n\n🎯 Consistency Level Comparison")
    print("=" * 50)
    
    character = PRESET_CHARACTERS["Modern Girl"]
    base_prompt = "school girl in classroom"
    
    levels = [
        (ConsistencyLevel.STRICT, "Strict Mode"),
        (ConsistencyLevel.MODERATE, "Moderate Mode"),
        (ConsistencyLevel.FLEXIBLE, "Flexible Mode")
    ]
    
    for level, name in levels:
        print(f"\n[{name}]")
        manager = ConsistencyManager(level)
        manager.set_character(character)
        
        enhanced = manager.generate_enhanced_prompt(base_prompt, "Today's class was really interesting")
        
        # 显示关键差异
        if "exact same character" in enhanced:
            print("✓ Contains strict consistency constraints")
        elif "consistent character" in enhanced:
            print("✓ Contains moderate consistency constraints")
        else:
            print("✓ Flexible consistency mode")
        
        print(f"Prompt length: {len(enhanced)} characters")

def main():
    """主演示函数"""
    print("🎭🎨 AI Role-Playing Chat + Text-to-Image System - Core Functionality Demo")
    print("=" * 80)
    
    try:
        demo_consistency_manager()
        demo_character_profiles()
        demo_prompt_engineering()
        demo_consistency_levels()
        
        print("\n\n✨ Demo finished!")
        print("Run 'python run.py' to start the full web interface")
        
    except Exception as e:
        print(f"❌ An error occurred during the demo: {e}")

if __name__ == "__main__":
    main()
