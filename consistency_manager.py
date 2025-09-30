"""
一致性管理器 - 确保角色外观和场景的连续性
"""
import json
import hashlib
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

class ConsistencyLevel(Enum):
    """一致性级别"""
    STRICT = "strict"      # 严格模式：完全一致的角色外观
    MODERATE = "moderate"  # 中等模式：允许轻微变化
    FLEXIBLE = "flexible"  # 灵活模式：允许较大变化但保持基本特征

@dataclass
class CharacterProfile:
    """角色档案"""
    name: str
    base_appearance: str  # 基础外观描述
    clothing: str         # 服装描述
    accessories: str      # 配饰描述
    personality: str      # 性格特征
    style_keywords: List[str]  # 艺术风格关键词
    unique_features: List[str]  # 独特特征（永不改变）
    
class SceneContext:
    """场景上下文管理"""
    def __init__(self):
        self.location = ""
        self.time_of_day = ""
        self.weather = ""
        self.mood = ""
        self.objects = []
        self.lighting = ""
        
    def update(self, **kwargs):
        """更新场景信息"""
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)

class ConsistencyManager:
    """一致性管理器"""
    
    def __init__(self, consistency_level: ConsistencyLevel = ConsistencyLevel.MODERATE):
        self.consistency_level = consistency_level
        self.character_profile: Optional[CharacterProfile] = None
        self.scene_context = SceneContext()
        self.image_history: List[Dict] = []
        self.style_embeddings: Dict[str, str] = {}
        
    def set_character(self, character_profile: CharacterProfile):
        """设置角色档案"""
        self.character_profile = character_profile
        self._generate_style_hash()
        
    def _generate_style_hash(self) -> str:
        """生成风格哈希值，用于保持视觉一致性"""
        if not self.character_profile:
            return ""
        
        # 结合角色关键特征生成唯一标识
        key_features = [
            self.character_profile.name,
            self.character_profile.base_appearance,
            self.character_profile.clothing,
            ",".join(self.character_profile.unique_features)
        ]
        
        combined = "|".join(key_features)
        hash_value = hashlib.md5(combined.encode()).hexdigest()[:12]
        return f"style_{hash_value}"
    
    def get_character_consistency_prompt(self) -> str:
        """获取角色一致性提示词"""
        if not self.character_profile:
            return ""
        
        # 构建一致性提示词
        consistency_prompt = []
        
        # 必须保持的特征
        consistency_prompt.extend([
            f"character: {self.character_profile.name}",
            self.character_profile.base_appearance,
            self.character_profile.clothing
        ])
        
        # 独特特征（永不改变）
        if self.character_profile.unique_features:
            consistency_prompt.extend(self.character_profile.unique_features)
        
        # 根据一致性级别添加约束
        if self.consistency_level == ConsistencyLevel.STRICT:
            consistency_prompt.append("exact same character design")
            consistency_prompt.append("identical appearance")
        elif self.consistency_level == ConsistencyLevel.MODERATE:
            consistency_prompt.append("consistent character design")
            consistency_prompt.append("same overall appearance")
        
        # 添加风格标识
        style_hash = self._generate_style_hash()
        if style_hash:
            consistency_prompt.append(f"[{style_hash}]")
        
        return ", ".join(consistency_prompt)
    
    def get_scene_context_prompt(self) -> str:
        """获取场景上下文提示词"""
        scene_elements = []
        
        if self.scene_context.location:
            scene_elements.append(f"location: {self.scene_context.location}")
        if self.scene_context.time_of_day:
            scene_elements.append(f"time: {self.scene_context.time_of_day}")
        if self.scene_context.weather:
            scene_elements.append(f"weather: {self.scene_context.weather}")
        if self.scene_context.lighting:
            scene_elements.append(f"lighting: {self.scene_context.lighting}")
        if self.scene_context.mood:
            scene_elements.append(f"mood: {self.scene_context.mood}")
        
        return ", ".join(scene_elements)
    
    def analyze_dialogue_for_scene_changes(self, dialogue: str) -> Dict[str, str]:
        """分析对话中的场景变化"""
        scene_changes = {}
        
        # 简单的关键词检测（可以用更复杂的NLP模型改进）
        location_keywords = {
            "library": "library", "room": "room", "garden": "garden",
            "corridor": "corridor", "classroom": "classroom", "outside": "outside"
        }
        
        time_keywords = {
            "morning": "morning", "noon": "noon", "afternoon": "afternoon",
            "evening": "evening", "night": "night"
        }
        
        mood_keywords = {
            "happy": "happy", "sad": "sad", "tense": "tense",
            "relaxed": "relaxed", "excited": "excited", "mysterious": "mysterious"
        }
        
        # 检测场景变化
        for keyword, english in location_keywords.items():
            if keyword in dialogue.lower():
                scene_changes["location"] = english
                
        for keyword, english in time_keywords.items():
            if keyword in dialogue.lower():
                scene_changes["time_of_day"] = english
                
        for keyword, english in mood_keywords.items():
            if keyword in dialogue.lower():
                scene_changes["mood"] = english
        
        return scene_changes
    
    def update_scene_from_dialogue(self, dialogue: str):
        """根据对话更新场景"""
        scene_changes = self.analyze_dialogue_for_scene_changes(dialogue)
        self.scene_context.update(**scene_changes)
    
    def generate_enhanced_prompt(self, base_prompt: str, dialogue: str) -> str:
        """生成增强的提示词"""
        # 更新场景
        self.update_scene_from_dialogue(dialogue)
        
        # 构建完整提示词
        prompt_parts = []
        
        # 基础提示词
        if base_prompt:
            prompt_parts.append(base_prompt)
        
        # 角色一致性
        character_prompt = self.get_character_consistency_prompt()
        if character_prompt:
            prompt_parts.append(character_prompt)
        
        # 场景上下文
        scene_prompt = self.get_scene_context_prompt()
        if scene_prompt:
            prompt_parts.append(scene_prompt)
        
        # 质量和风格提示词
        quality_prompts = [
            "masterpiece", "best quality", "ultra detailed", 
            "professional illustration", "perfect anatomy",
            "detailed background", "atmospheric lighting"
        ]
        
        # 根据角色风格添加艺术风格
        if self.character_profile and self.character_profile.style_keywords:
            quality_prompts.extend(self.character_profile.style_keywords)
        
        prompt_parts.extend(quality_prompts)
        
        # 组合最终提示词
        final_prompt = ", ".join(prompt_parts)
        
        # 记录到历史
        self.image_history.append({
            "prompt": final_prompt,
            "dialogue": dialogue,
            "scene_state": self.scene_context.__dict__.copy()
        })
        
        return final_prompt
    
    def get_negative_prompt(self) -> str:
        """获取负面提示词"""
        base_negative = [
            "low quality", "worst quality", "bad anatomy", "bad hands", 
            "bad face", "ugly", "blurry", "distorted", "mutation", 
            "deformed", "extra limbs", "missing limbs", "floating limbs",
            "disconnected limbs", "malformed hands", "poor hand anatomy"
        ]
        
        # 根据一致性级别添加特定负面词
        if self.consistency_level == ConsistencyLevel.STRICT:
            base_negative.extend([
                "different character", "character change", "inconsistent design"
            ])
        
        return ", ".join(base_negative)
    
    def suggest_prompt_improvements(self, current_prompt: str) -> List[str]:
        """建议提示词改进"""
        suggestions = []
        
        # 检查是否包含必要元素
        if not self.character_profile:
            suggestions.append("Suggest setting a detailed character profile.")
            return suggestions
        
        # 检查角色特征
        if self.character_profile.name.lower() not in current_prompt.lower():
            suggestions.append(f"Suggest explicitly including the character's name: {self.character_profile.name}")
        
        # 检查独特特征
        missing_features = []
        for feature in self.character_profile.unique_features:
            if feature.lower() not in current_prompt.lower():
                missing_features.append(feature)
        
        if missing_features:
            suggestions.append(f"Suggest including unique features: {', '.join(missing_features)}")
        
        # 检查艺术风格
        if not any(style in current_prompt for style in self.character_profile.style_keywords):
            suggestions.append(f"Suggest adding an art style: {', '.join(self.character_profile.style_keywords)}")
        
        return suggestions
    
    def export_consistency_config(self) -> Dict:
        """导出一致性配置"""
        config = {
            "consistency_level": self.consistency_level.value,
            "character_profile": {
                "name": self.character_profile.name,
                "base_appearance": self.character_profile.base_appearance,
                "clothing": self.character_profile.clothing,
                "accessories": self.character_profile.accessories,
                "personality": self.character_profile.personality,
                "style_keywords": self.character_profile.style_keywords,
                "unique_features": self.character_profile.unique_features
            } if self.character_profile else None,
            "scene_context": self.scene_context.__dict__,
            "style_hash": self._generate_style_hash()
        }
        return config
    
    def import_consistency_config(self, config: Dict):
        """导入一致性配置"""
        # 设置一致性级别
        self.consistency_level = ConsistencyLevel(config.get("consistency_level", "moderate"))
        
        # 恢复角色档案
        if config.get("character_profile"):
            char_data = config["character_profile"]
            self.character_profile = CharacterProfile(
                name=char_data["name"],
                base_appearance=char_data["base_appearance"],
                clothing=char_data["clothing"],
                accessories=char_data["accessories"],
                personality=char_data["personality"],
                style_keywords=char_data["style_keywords"],
                unique_features=char_data["unique_features"]
            )
        
        # 恢复场景上下文
        if config.get("scene_context"):
            self.scene_context.update(**config["scene_context"])

# 预定义角色模板
PRESET_CHARACTERS = {
    "Elf Mage": CharacterProfile(
        name="Elara",
        base_appearance="A young, beautiful elf woman with pointed ears, long silver hair, emerald green eyes, and fair skin.",
        clothing="A dark blue magic robe with a golden belt and magic gem decorations.",
        accessories="A magic staff, a crystal necklace, and a spellbook.",
        personality="Intelligent, wise, gentle, and kind, with a passion for magic.",
        style_keywords=["anime style", "fantasy art", "magic fantasy"],
        unique_features=["silver hair", "pointed elf ears", "emerald eyes", "magic staff"]
    ),
    
    "Samurai Girl": CharacterProfile(
        name="Sakura",
        base_appearance="A young Japanese samurai girl with long black hair tied in a ponytail, dark brown eyes, and a determined expression.",
        clothing="Traditional samurai attire with dark red armor and a sword at her waist.",
        accessories="A katana, wrist guards, and a headband.",
        personality="Brave, strong, with a sense of justice and traditional values.",
        style_keywords=["anime style", "samurai art", "traditional japanese"],
        unique_features=["katana sword", "samurai armor", "ponytail hairstyle", "determined expression"]
    ),
    
    "Modern Girl": CharacterProfile(
        name="Mika",
        base_appearance="A cute modern girl with short brown hair, big eyes, and a sweet smile.",
        clothing="School style: white shirt, plaid skirt, and sneakers.",
        accessories="A backpack, a hair clip, and a mobile phone.",
        personality="Lively, cheerful, curious, and friendly.",
        style_keywords=["anime style", "modern casual", "school uniform"],
        unique_features=["short brown hair", "big eyes", "sweet smile", "school uniform"]
    )
}
