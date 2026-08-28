import pygame.font
from time import sleep

class CountDown:
    """管理游戏中的倒计时"""

    def __init__(self, ai_game):
        """初始化倒计时设置"""
        self.ai_game = ai_game
        self.screen = ai_game.screen
        self.screen_rect = self.screen.get_rect()
        self.settings = ai_game.settings
        self.audio = ai_game.audio

        # 倒计时的字体设置
        self.text_color = (255, 0, 0)
        self.font = pygame.font.Font(None, 60)

        # 初始化倒计时
        self.countdown_time = self.settings.max_countdown
        self.prep_countdown()

    def prep_countdown(self):
        """将倒计时渲染为图像"""
        countdown_str = str(self.countdown_time)
        self.countdown_image = self.font.render(countdown_str, True, self.text_color, None)

        # 将倒计时放在屏幕中央
        self.countdown_rect = self.countdown_image.get_rect()
        self.countdown_rect.center = self.screen_rect.center

    def update(self):
        """更新倒计时"""
        self.countdown_time -= 1
        self.prep_countdown()

    def draw_countdown(self):
        """绘制倒计时图像"""
        self.screen.blit(self.countdown_image, self.countdown_rect)

    def begin_countdown(self):
        """在屏幕中央依次显示倒计时"""
        self.countdown_time = self.settings.max_countdown
        self.audio.play_count_down()
        while self.countdown_time >= 0:
            self.prep_countdown()
            self.ai_game._update_screen()
            self.draw_countdown()
            pygame.display.flip() 
            self.update()
            sleep(1)