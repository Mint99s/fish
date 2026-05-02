# 排行榜系统
import json
import os
from datetime import datetime
from config import *


class LeaderboardEntry:
    """排行榜条目"""
    
    def __init__(self, score, wave, survival_time, date=None):
        self.score = score
        self.wave = wave
        self.survival_time = survival_time
        self.date = date if date else datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
    def to_dict(self):
        """转换为字典"""
        return {
            "score": self.score,
            "wave": self.wave,
            "survival_time": self.survival_time,
            "date": self.date
        }
        
    @classmethod
    def from_dict(cls, data):
        """从字典创建"""
        return cls(
            score=data.get("score", 0),
            wave=data.get("wave", 1),
            survival_time=data.get("survival_time", 0),
            date=data.get("date", "")
        )
        
    def format_survival_time(self):
        """格式化生存时间"""
        minutes = int(self.survival_time // 60)
        seconds = int(self.survival_time % 60)
        return f"{minutes:02d}:{seconds:02d}"


class Leaderboard:
    """排行榜管理器"""
    
    def __init__(self, filename=None):
        self.filename = filename if filename else LEADERBOARD_FILE
        self.entries = []
        
        # 加载已保存的排行榜
        self._load()
        
    def _get_filepath(self):
        """获取文件完整路径"""
        # 检查是否是绝对路径
        if os.path.isabs(self.filename):
            return self.filename
            
        # 相对于当前工作目录
        return os.path.join(os.getcwd(), self.filename)
        
    def _load(self):
        """加载排行榜数据"""
        filepath = self._get_filepath()
        
        if os.path.exists(filepath):
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    
                # 解析数据
                self.entries = []
                for entry_data in data.get("entries", []):
                    entry = LeaderboardEntry.from_dict(entry_data)
                    self.entries.append(entry)
                    
                # 按分数排序
                self._sort_entries()
                
            except (json.JSONDecodeError, KeyError, IOError):
                # 文件损坏或读取错误，创建空的
                self.entries = []
                self._save()
        else:
            # 文件不存在，创建默认数据
            self._create_default_entries()
            self._save()
            
    def _save(self):
        """保存排行榜数据"""
        filepath = self._get_filepath()
        
        try:
            # 准备数据
            data = {
                "entries": [entry.to_dict() for entry in self.entries]
            }
            
            # 写入文件
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
                
        except IOError as e:
            print(f"警告：无法保存排行榜: {e}")
            
    def _create_default_entries(self):
        """创建默认排行榜条目"""
        default_entries = [
            LeaderboardEntry(score=1000, wave=5, survival_time=180, date="2026-01-01 12:00:00"),
            LeaderboardEntry(score=800, wave=4, survival_time=150, date="2026-01-02 12:00:00"),
            LeaderboardEntry(score=600, wave=3, survival_time=120, date="2026-01-03 12:00:00"),
            LeaderboardEntry(score=400, wave=2, survival_time=90, date="2026-01-04 12:00:00"),
            LeaderboardEntry(score=200, wave=1, survival_time=60, date="2026-01-05 12:00:00"),
        ]
        self.entries = default_entries
        
    def _sort_entries(self):
        """按分数排序条目"""
        # 按分数降序，分数相同则按波数，再按生存时间
        self.entries.sort(
            key=lambda x: (-x.score, -x.wave, -x.survival_time)
        )
        
        # 限制最大数量
        if len(self.entries) > LEADERBOARD_MAX_ENTRIES:
            self.entries = self.entries[:LEADERBOARD_MAX_ENTRIES]
            
    def add_score(self, score, wave, survival_time):
        """添加分数到排行榜"""
        entry = LeaderboardEntry(score, wave, survival_time)
        self.entries.append(entry)
        self._sort_entries()
        self._save()
        
    def get_top_scores(self, count=None):
        """获取最高分数"""
        if count is None:
            count = LEADERBOARD_MAX_ENTRIES
            
        return self.entries[:min(count, len(self.entries))]
        
    def get_rank(self, score):
        """获取指定分数的排名"""
        # 计算有多少个分数比给定分数高
        rank = 1
        for entry in self.entries:
            if entry.score > score:
                rank += 1
                
        return rank
        
    def is_high_score(self, score):
        """检查是否是高分（可以进入排行榜）"""
        if len(self.entries) < LEADERBOARD_MAX_ENTRIES:
            return True
            
        # 检查是否比最后一名分数高
        if self.entries:
            return score > self.entries[-1].score
            
        return True
        
    def clear(self):
        """清空排行榜"""
        self._create_default_entries()
        self._save()
        
    def get_entry_count(self):
        """获取条目数量"""
        return len(self.entries)
