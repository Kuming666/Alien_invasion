import pygame

class Audio:
    """管理游戏中的音频"""

    def __init__(self):
        """初始化音频设置"""
        pygame.mixer.init()
        pygame.mixer.music.load("audio/bg_music.wav")
        self.bg_music = pygame.mixer.music
        self.mouse_click = pygame.mixer.Sound("audio/mouse_click.wav")
        self.laser_shot = pygame.mixer.Sound("audio/laser_shot.wav")
        self.bullet_alien_collision = pygame.mixer.Sound("audio/bullet_aliens_collision.wav")
        self.ship_alien_collision = pygame.mixer.Sound("audio/ship_aliens_collision.wav")
        self.lever_up = pygame.mixer.Sound("audio/lever_up.wav")
        self.count_down = pygame.mixer.Sound("audio/count_down.wav")

    def play_bg_music(self):
        """播放背景音乐"""
        self.bg_music.play(-1)

    def pause_bg_music(self):
        """停止背景音乐"""
        self.bg_music.pause()

    def unpause_bg_music(self):
        """继续播放背景音乐"""
        self.bg_music.unpause()

    def play_mouse_click(self):
        """播放鼠标点击音效"""
        self.mouse_click.play()

    def play_laser_shot(self):
        """播放激光发射音效"""
        self.laser_shot.set_volume(0.3)
        self.laser_shot.play()

    def play_bullet_alien_collision(self):
        """播放子弹与外星人碰撞音效"""
        self.bullet_alien_collision.play()

    def play_ship_alien_collision(self):
        """播放飞船与外星人碰撞音效"""
        self.ship_alien_collision.play()

    def play_lever_up(self):
        """播放升级音效"""
        self.lever_up.play()

    def play_count_down(self):
        """播放倒计时音效"""
        self.count_down.set_volume(0.2)
        self.count_down.play(maxtime=4000)