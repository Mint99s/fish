# 进化系统
from config import *


class EvolutionManager:
    """进化管理器"""
    
    def __init__(self):
        self.current_level = 1
        self.levels = EVOLUTION_LEVELS
        
    def update(self, player_size):
        """根据玩家大小更新进化等级"""
        # 从高到低检查，找到匹配的等级
        new_level = 1
        for level_data in reversed(self.levels):
            if player_size >= level_data["min_size"]:
                new_level = level_data["level"]
                break
                
        self.current_level = new_level
        
    def get_level_data(self, player_size=None):
        """获取当前等级数据"""
        if player_size is None:
            # 基于当前等级
            for level_data in self.levels:
                if level_data["level"] == self.current_level:
                    return level_data
            return self.levels[0]
        else:
            # 基于给定大小
            for level_data in reversed(self.levels):
                if player_size >= level_data["min_size"]:
                    return level_data
            return self.levels[0]
            
    def get_next_level_data(self):
        """获取下一级数据"""
        if self.current_level < len(self.levels):
            for level_data in self.levels:
                if level_data["level"] == self.current_level + 1:
                    return level_data
        return None
        
    def get_progress_to_next_level(self, player_size):
        """获取到下一级的进度（0.0 到 1.0）"""
        next_level = self.get_next_level_data()
        
        if next_level is None:
            # 已经是最高级
            return 1.0
            
        current_level_data = self.get_level_data()
        
        if current_level_data["level"] == next_level["level"]:
            return 1.0
            
        # 计算进度
        current_min = current_level_data["min_size"]
        next_min = next_level["min_size"]
        
        progress = (player_size - current_min) / (next_min - current_min)
        return max(0.0, min(1.0, progress))
        
    def get_speed_bonus(self):
        """获取当前等级的速度加成"""
        level_data = self.get_level_data()
        return level_data.get("speed_bonus", 0)
        
    def is_max_level(self):
        """检查是否达到最高等级"""
        return self.current_level >= len(self.levels)
        
    def get_all_levels(self):
        """获取所有等级数据"""
        return self.levels
