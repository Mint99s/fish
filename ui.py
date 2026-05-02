# UI系统
import pygame
import math
from config import *


class UIManager:
    """UI管理器"""
    
    def __init__(self, screen, assets):
        self.screen = screen
        self.assets = assets
        self.fonts = assets.get("fonts", {})
        
        # 确保有默认字体
        self._setup_fonts()
        
    def _setup_fonts(self):
        """设置字体"""
        if not self.fonts:
            # 创建默认字体
            self.fonts = {
                "small": pygame.font.Font(None, 16),
                "medium": pygame.font.Font(None, 24),
                "large": pygame.font.Font(None, 36),
                "title": pygame.font.Font(None, 48),
            }
            
    def _render_text(self, text, font_key, color=WHITE, antialias=True):
        """渲染文本"""
        font = self.fonts.get(font_key, self.fonts["medium"])
        return font.render(text, antialias, color)
        
    def draw_menu(self):
        """绘制主菜单"""
        screen_width, screen_height = self.screen.get_size()
        
        # 绘制标题
        title_text = self._render_text("细胞吞噬进化", "title", CYAN)
        title_rect = title_text.get_rect(center=(screen_width // 2, screen_height // 3))
        self.screen.blit(title_text, title_rect)
        
        subtitle_text = self._render_text("Cell Evolution", "large", (150, 200, 255))
        subtitle_rect = subtitle_text.get_rect(center=(screen_width // 2, screen_height // 3 + 50))
        self.screen.blit(subtitle_text, subtitle_rect)
        
        # 绘制菜单选项
        options = [
            ("开始游戏 - 按 Enter", "medium", GREEN),
            ("排行榜 - 按 L", "medium", YELLOW),
        ]
        
        start_y = screen_height // 2
        for i, (text, font_key, color) in enumerate(options):
            option_text = self._render_text(text, font_key, color)
            option_rect = option_text.get_rect(center=(screen_width // 2, start_y + i * 60))
            self.screen.blit(option_text, option_rect)
            
        # 绘制控制说明
        controls = [
            "鼠标移动 - 控制方向",
            "空格键 - 加速技能",
            "S键 - 分裂技能",
            "ESC - 暂停/返回菜单",
        ]
        
        controls_y = screen_height - 150
        for i, control in enumerate(controls):
            control_text = self._render_text(control, "small", GRAY)
            control_rect = control_text.get_rect(center=(screen_width // 2, controls_y + i * 25))
            self.screen.blit(control_text, control_rect)
            
    def draw_game_ui(self, score, wave, game_time, player, skill_manager, evolution_manager):
        """绘制游戏内UI"""
        screen_width, screen_height = self.screen.get_size()
        
        # 左上角信息面板
        panel_x = 20
        panel_y = 20
        
        # 分数
        score_text = self._render_text(f"分数: {score}", "large", GOLD)
        self.screen.blit(score_text, (panel_x, panel_y))
        
        # 波数
        wave_text = self._render_text(f"波次: {wave}", "medium", ORANGE)
        self.screen.blit(wave_text, (panel_x, panel_y + 40))
        
        # 生存时间
        minutes = int(game_time // 60)
        seconds = int(game_time % 60)
        time_text = self._render_text(f"时间: {minutes:02d}:{seconds:02d}", "medium", CYAN)
        self.screen.blit(time_text, (panel_x, panel_y + 70))
        
        # 右上角进化信息
        level_data = evolution_manager.get_level_data(player.size)
        level_text = self._render_text(f"等级: {level_data['name']}", "medium", level_data["color"])
        level_rect = level_text.get_rect(topright=(screen_width - 20, 20))
        self.screen.blit(level_text, level_rect)
        
        # 进化进度条
        if not evolution_manager.is_max_level():
            next_level = evolution_manager.get_next_level_data()
            if next_level:
                progress = evolution_manager.get_progress_to_next_level(player.size)
                bar_width = 200
                bar_height = 15
                bar_x = screen_width - bar_width - 20
                bar_y = 60
                
                # 背景
                pygame.draw.rect(
                    self.screen,
                    (50, 50, 80),
                    (bar_x, bar_y, bar_width, bar_height),
                    border_radius=5
                )
                
                # 填充
                fill_width = int(bar_width * progress)
                if fill_width > 0:
                    pygame.draw.rect(
                        self.screen,
                        level_data["color"],
                        (bar_x, bar_y, fill_width, bar_height),
                        border_radius=5
                    )
                    
                # 文字
                progress_text = self._render_text(
                    f"下一等级: {int(player.size)}/{next_level['min_size']}",
                    "small",
                    WHITE
                )
                progress_rect = progress_text.get_rect(midtop=(screen_width - bar_width // 2 - 20, bar_y + 20))
                self.screen.blit(progress_text, progress_rect)
                
        # 底部技能栏
        self._draw_skill_bar(skill_manager, player)
        
    def _draw_skill_bar(self, skill_manager, player):
        """绘制技能栏"""
        screen_width, screen_height = self.screen.get_size()
        
        # 技能按钮位置
        skill_y = screen_height - 90
        spacing = 80
        
        # 技能1: 加速 (空格键)
        boost_skill = skill_manager.get_skill("speed_boost")
        self._draw_skill_button(
            x=screen_width // 2 - spacing,
            y=skill_y,
            name="加速",
            key="空格",
            skill=boost_skill,
            color=YELLOW,
            ready_color=(255, 255, 150),
            is_active=player.speed_boost_active
        )
        
        # 技能2: 分裂 (S键)
        split_skill = skill_manager.get_skill("split")
        can_split = player.size >= SPLIT_MIN_SIZE
        self._draw_skill_button(
            x=screen_width // 2 + spacing,
            y=skill_y,
            name="分裂",
            key="S",
            skill=split_skill,
            color=CYAN,
            ready_color=(150, 255, 255),
            is_active=player.is_split,
            disabled=not can_split
        )
        
        # 分裂尺寸提示
        if not can_split:
            hint_text = self._render_text(f"需要大小: {SPLIT_MIN_SIZE}", "small", RED)
            hint_rect = hint_text.get_rect(midtop=(screen_width // 2 + spacing, skill_y + 70))
            self.screen.blit(hint_text, hint_rect)
            
    def _draw_skill_button(self, x, y, name, key, skill, color, ready_color, is_active=False, disabled=False):
        """绘制单个技能按钮"""
        button_size = 60
        
        # 按钮位置（中心）
        button_rect = pygame.Rect(
            x - button_size // 2,
            y - button_size // 2,
            button_size,
            button_size
        )
        
        # 背景
        if disabled:
            bg_color = (50, 50, 50, 200)
        elif is_active:
            bg_color = (*ready_color, 255)
        elif skill and skill.is_ready:
            bg_color = (*color, 200)
        else:
            bg_color = (*color, 100)
            
        # 创建带透明度的表面
        surface = pygame.Surface((button_size, button_size), pygame.SRCALPHA)
        pygame.draw.rect(
            surface,
            bg_color,
            (0, 0, button_size, button_size),
            border_radius=10
        )
        
        # 边框
        border_color = WHITE if skill and skill.is_ready else (100, 100, 100)
        if disabled:
            border_color = (80, 80, 80)
        pygame.draw.rect(
            surface,
            border_color,
            (0, 0, button_size, button_size),
            3,
            border_radius=10
        )
        
        # 冷却遮罩
        if skill and not skill.is_ready and not disabled:
            cooldown_percent = skill.get_cooldown_percent()
            # 从底部向上填充
            mask_height = int(button_size * (1 - cooldown_percent))
            if mask_height > 0:
                mask_rect = pygame.Rect(0, button_size - mask_height, button_size, mask_height)
                pygame.draw.rect(
                    surface,
                    (0, 0, 0, 150),
                    mask_rect
                )
                
                # 冷却时间数字
                cooldown_text = self._render_text(f"{skill.current_cooldown:.1f}", "small", WHITE)
                cooldown_rect = cooldown_text.get_rect(center=(button_size // 2, button_size // 2))
                surface.blit(cooldown_text, cooldown_rect)
                
        # 绘制到屏幕
        self.screen.blit(surface, button_rect)
        
        # 技能名称
        name_text = self._render_text(name, "small", WHITE if not disabled else GRAY)
        name_rect = name_text.get_rect(midtop=(x, y + button_size // 2 + 5))
        self.screen.blit(name_text, name_rect)
        
        # 按键提示
        key_text = self._render_text(f"[{key}]", "small", GRAY)
        key_rect = key_text.get_rect(midbottom=(x, y - button_size // 2 - 5))
        self.screen.blit(key_text, key_rect)
        
    def draw_pause_overlay(self):
        """绘制暂停覆盖层"""
        screen_width, screen_height = self.screen.get_size()
        
        # 半透明背景
        overlay = pygame.Surface((screen_width, screen_height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        self.screen.blit(overlay, (0, 0))
        
        # 暂停文字
        pause_text = self._render_text("游戏暂停", "title", WHITE)
        pause_rect = pause_text.get_rect(center=(screen_width // 2, screen_height // 2 - 40))
        self.screen.blit(pause_text, pause_rect)
        
        # 选项
        options = [
            ("按 Enter 或 ESC 继续", "medium", GREEN),
            ("按 M 返回主菜单", "medium", ORANGE),
        ]
        
        for i, (text, font_key, color) in enumerate(options):
            option_text = self._render_text(text, font_key, color)
            option_rect = option_text.get_rect(center=(screen_width // 2, screen_height // 2 + 20 + i * 50))
            self.screen.blit(option_text, option_rect)
            
    def draw_game_over(self, score, wave, survival_time):
        """绘制游戏结束画面"""
        screen_width, screen_height = self.screen.get_size()
        
        # 半透明背景
        overlay = pygame.Surface((screen_width, screen_height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))
        
        # 游戏结束标题
        game_over_text = self._render_text("游戏结束", "title", RED)
        game_over_rect = game_over_text.get_rect(center=(screen_width // 2, screen_height // 4))
        self.screen.blit(game_over_text, game_over_rect)
        
        # 分数信息
        stats_y = screen_height // 2 - 60
        
        score_text = self._render_text(f"最终分数: {score}", "large", GOLD)
        score_rect = score_text.get_rect(center=(screen_width // 2, stats_y))
        self.screen.blit(score_text, score_rect)
        
        wave_text = self._render_text(f"到达波次: {wave}", "medium", ORANGE)
        wave_rect = wave_text.get_rect(center=(screen_width // 2, stats_y + 45))
        self.screen.blit(wave_text, wave_rect)
        
        minutes = int(survival_time // 60)
        seconds = int(survival_time % 60)
        time_text = self._render_text(f"生存时间: {minutes:02d}:{seconds:02d}", "medium", CYAN)
        time_rect = time_text.get_rect(center=(screen_width // 2, stats_y + 85))
        self.screen.blit(time_text, time_rect)
        
        # 选项
        options = [
            ("按 Enter 再来一局", "medium", GREEN),
            ("按 M 返回主菜单", "medium", YELLOW),
        ]
        
        options_y = screen_height - 150
        for i, (text, font_key, color) in enumerate(options):
            option_text = self._render_text(text, font_key, color)
            option_rect = option_text.get_rect(center=(screen_width // 2, options_y + i * 50))
            self.screen.blit(option_text, option_rect)
            
    def draw_leaderboard(self, entries):
        """绘制排行榜"""
        screen_width, screen_height = self.screen.get_size()
        
        # 标题
        title_text = self._render_text("排行榜", "title", GOLD)
        title_rect = title_text.get_rect(center=(screen_width // 2, 60))
        self.screen.blit(title_text, title_rect)
        
        # 表头
        header_y = 120
        headers = [
            ("排名", 100),
            ("分数", 250),
            ("波次", 400),
            ("时间", 550),
        ]
        
        for text, x in headers:
            header_text = self._render_text(text, "medium", CYAN)
            header_rect = header_text.get_rect(midtop=(x, header_y))
            self.screen.blit(header_text, header_rect)
            
        # 分隔线
        pygame.draw.line(
            self.screen,
            CYAN,
            (50, header_y + 30),
            (screen_width - 50, header_y + 30),
            2
        )
        
        # 条目
        if entries:
            for i, entry in enumerate(entries):
                entry_y = header_y + 50 + i * 40
                
                # 排名颜色
                if i == 0:
                    rank_color = GOLD
                elif i == 1:
                    rank_color = (192, 192, 192)  # 银
                elif i == 2:
                    rank_color = (205, 127, 50)  # 铜
                else:
                    rank_color = WHITE
                    
                # 排名
                rank_text = self._render_text(f"#{i + 1}", "medium", rank_color)
                rank_rect = rank_text.get_rect(midtop=(100, entry_y))
                self.screen.blit(rank_text, rank_rect)
                
                # 分数
                score_text = self._render_text(f"{entry.score}", "medium", WHITE)
                score_rect = score_text.get_rect(midtop=(250, entry_y))
                self.screen.blit(score_text, score_rect)
                
                # 波次
                wave_text = self._render_text(f"{entry.wave}", "medium", ORANGE)
                wave_rect = wave_text.get_rect(midtop=(400, entry_y))
                self.screen.blit(wave_text, wave_rect)
                
                # 时间
                time_text = self._render_text(entry.format_survival_time(), "medium", CYAN)
                time_rect = time_text.get_rect(midtop=(550, entry_y))
                self.screen.blit(time_text, time_rect)
        else:
            # 空排行榜
            empty_text = self._render_text("暂无记录", "large", GRAY)
            empty_rect = empty_text.get_rect(center=(screen_width // 2, screen_height // 2))
            self.screen.blit(empty_text, empty_rect)
            
        # 返回提示
        return_text = self._render_text("按 Enter 或 ESC 返回主菜单", "medium", YELLOW)
        return_rect = return_text.get_rect(center=(screen_width // 2, screen_height - 50))
        self.screen.blit(return_text, return_rect)
