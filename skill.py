# -*- coding: utf-8 -*-
# 技能系统
from config import *


class Skill:
    """单个技能类"""
    
    def __init__(self, name, cooldown, icon_key=None):
        self.name = name
        self.cooldown = cooldown
        self.current_cooldown = 0
        self.icon_key = icon_key
        self.is_ready = True
        
    def update(self, dt):
        """更新冷却时间"""
        if self.current_cooldown > 0:
            self.current_cooldown -= dt
            if self.current_cooldown <= 0:
                self.current_cooldown = 0
                self.is_ready = True
                
    def use(self):
        """使用技能"""
        if self.is_ready:
            self.is_ready = False
            self.current_cooldown = self.cooldown
            return True
        return False
        
    def get_cooldown_percent(self):
        """获取冷却百分比（0.0 到 1.0）"""
        if self.cooldown <= 0:
            return 1.0
        return 1.0 - (self.current_cooldown / self.cooldown)


class SkillManager:
    """技能管理器"""
    
    def __init__(self):
        self.skills = {}
        
        # 创建技能
        self._create_skills()
        
    def _create_skills(self):
        """创建所有技能"""
        # 加速技能
        self.skills["speed_boost"] = Skill(
            name="speed_boost",
            cooldown=SKILL_SPEED_BOOST_COOLDOWN,
            icon_key="boost"
        )
        
        # 分裂技能
        self.skills["split"] = Skill(
            name="split",
            cooldown=SKILL_SPLIT_COOLDOWN,
            icon_key="split"
        )
        
    def update(self, dt):
        """更新所有技能"""
        for skill in self.skills.values():
            skill.update(dt)
            
    def can_use_skill(self, skill_name):
        """检查是否可以使用技能"""
        if skill_name in self.skills:
            return self.skills[skill_name].is_ready
        return False
        
    def use_skill(self, skill_name):
        """使用技能"""
        if skill_name in self.skills:
            return self.skills[skill_name].use()
        return False
        
    def get_skill(self, skill_name):
        """获取技能对象"""
        return self.skills.get(skill_name)
        
    def get_all_skills(self):
        """获取所有技能"""
        return self.skills
        
    def reset_all_cooldowns(self):
        """重置所有技能冷却"""
        for skill in self.skills.values():
            skill.current_cooldown = 0
            skill.is_ready = True
