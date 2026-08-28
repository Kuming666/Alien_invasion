import sys
from time import sleep
import pygame
from pathlib import Path

from settings import Settings
from game_stats import GameStats
from ship import Ship
from bullet import Bullet
from alien import Alien
from button import Button
from scoreboard import Scoreboard
from audio import Audio
from count_down import CountDown

class AlienInvasion:
    def __init__(self):
        """初始化游戏并创建资源"""
        pygame.init()

        self.clock = pygame.time.Clock()
        self.settings =Settings()
        self.screen = pygame.display.set_mode((self.settings.screen_width,self.settings.screen_height))
        pygame.display.set_caption("Alien Invasion")
        self.audio = Audio()
        self.count_down = CountDown(self)
        
        #新建一个指向最高分的路径
        self.path_high_score = Path("data/high_score.txt")
        
        #创建一个用于存储游戏统计信息的实例,并创建记分牌
        self.stats = GameStats(self)
        self.sb = Scoreboard(self)
        
        self.ship = Ship(self)
        self.bullets = pygame.sprite.Group()
        self.aliens = pygame.sprite.Group()

        self._create_fleet()

        #让游戏在一开始处于非活动状态
        self.game_active = False
        self.game_pause = False

        #创建play按钮
        self.play_button = Button(self, "Play")
        self.go_on_buttun = Button(self, "Go on ")

    def run_game(self):
        """开始游戏主循环"""
        self.audio.play_bg_music()
        self.audio.pause_bg_music()
        while True:
            self._check_events()
            if self.game_active and not self.game_pause:
                self.ship.update()
                self._update_bullets()
                self._update_aliens()
            self._update_screen()
            self.clock.tick(60)

    def _check_events(self):
         """响应按键和鼠标事件"""
         for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self._quit_game()
            elif event.type == pygame.KEYDOWN:
                self._check_keydown_events(event)
            elif event.type == pygame.KEYUP:
                self._check_keyup_events(event)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                self._check_play_botton(mouse_pos)
                self._check_Go_on_botton(mouse_pos)
                
    def _check_keydown_events(self,event):
        """响应按下"""                                          
        if event.key == pygame.K_RIGHT:
            self.ship.moving_right = True
        elif event.key == pygame.K_LEFT:
            self.ship.moving_left = True
        elif event.key == pygame.K_q:
            self._quit_game()
        elif event.key == pygame.K_RETURN and not self.game_active:
            self._start_game()
        elif event.key == pygame.K_0:
            self.game_pause = not self.game_pause
            if self.game_pause:
                self.audio.pause_bg_music()
                pygame.mouse.set_visible(True)
            else:
                self.count_down.begin_countdown()
                self.audio.unpause_bg_music()
                pygame.mouse.set_visible(False)
        elif event.key == pygame.K_SPACE and self.game_active and not self.game_pause:
            if len(self.bullets) < self.settings.bullet_allowed:
                self.audio.play_laser_shot()
            self._fire_bullet()

    def _check_keyup_events(self,event):
        """响应释放"""
        if event.key == pygame.K_RIGHT:
            self.ship.moving_right = False
        elif event.key == pygame.K_LEFT:
            self.ship.moving_left = False

    def _check_play_botton(self, mouse_pos):
        """在玩家单击Play按钮时开始游戏"""
        botton_clicked = self.play_button.rect.collidepoint(mouse_pos)
        if botton_clicked and not self.game_active:
            self.audio.play_mouse_click()
            self._start_game()

    def _check_Go_on_botton(self, mouse_pos):
        """在玩家单击Go on按钮时继续游戏"""
        botton_clicked = self.go_on_buttun.rect.collidepoint(mouse_pos)
        if botton_clicked and self.game_active and self.game_pause:
            self.audio.play_mouse_click()
            self.game_pause = False
            self.count_down.begin_countdown()  
            self.audio.unpause_bg_music()
            pygame.mouse.set_visible(False)

    def _start_game(self):
        """重新开始游戏"""
        #播放背景音乐
        self.audio.unpause_bg_music()
        #重置相关设置
        self.settings.initialize_dynamic_settings()
        self.stats.reset_stats()
        self.game_active = True
        self.bullets.empty()
        self.aliens.empty()
        self.sb.prep_score()
        self.sb.prep_lever()
        self.sb.prep_ships_left()

        #创建一支新的外星舰队,并将飞船放在屏幕底部的中央
        self._create_fleet()
        self.ship.center_ship()

        #隐藏光标
        pygame.mouse.set_visible(False)

    def _quit_game(self):
        """退出游戏"""
        self._save_high_score()
        pygame.quit()
        sys.exit()

    def _save_high_score(self):
        """保存最高分到文件"""
        self.path_high_score.write_text(str(self.stats.high_score))

    def _fire_bullet(self):
        """创建一颗子弹,并将其加入编组bullets"""
        if len(self.bullets) < self.settings.bullet_allowed:
            new_bullet = Bullet(self)
            self.bullets.add(new_bullet)

    def _update_bullets(self):
        """更新子弹的位置并删除已消失的子弹"""
        #更新子弹的位置
        self.bullets.update()

        #删除已经消失的子弹
        for bullet in self.bullets.copy():
            if bullet.rect.bottom <= 0:
                self.bullets.remove(bullet)

        self._check_bullet_alien_collisions()

    def _check_bullet_alien_collisions(self):
        #检查是否有子弹击中了外星人
        #如果是,就删除相应的子弹和外星人,并加分
        collisions = pygame.sprite.groupcollide(self.bullets, self.aliens, True, True)
        if collisions:
            self.audio.play_bullet_alien_collision()
            for aliens in collisions.values():
                self.stats.score += self.settings.alien_points * len(aliens)
            self.sb.prep_score()
            self.sb.check_high_score()

        if not self.aliens:
            sleep(1)

            #删除现有子弹并创建一个新的外星舰队
            self.bullets.empty()
            self._create_fleet()
            self.settings.increase_speed()

            #提高等级
            self.stats.lever += 1
            self.audio.play_lever_up()
            self.sb.prep_lever()

    def _update_aliens(self):
        """更新外星舰队中所有外星人的位置"""
        self._check_fleet_edges()
        self.aliens.update()

        #检测外星人和飞船之间的碰撞
        if pygame.sprite.spritecollideany(self.ship, self.aliens):
            self._ship_hit()

        #检查是否有外星人到达了屏幕的下边缘
        self._check_aliens_bottom()

    def _create_fleet(self):
        """创建一个外星舰队"""
        #创建一个外星人,再不断添加,直到没有空间为止
        #外星人的间距为外星人的宽度和外星人的高度
        alien = Alien(self)
        alien_width, alien_height = alien.rect.size

        current_x, current_y = alien_width, alien_height
        while current_y < (self.settings.screen_height - 6 * alien_height):
            while current_x < (self.settings.screen_width - 2 * alien_width):
                self._create_alien(current_x, current_y)
                current_x += 2 * alien_width
            #添加一行外星人后,重置x值并递增y值
            current_x = alien_width
            current_y += 2 * alien_height

    def _create_alien(self,x_position, y_position):
        """创建一个外星人并将其放到当前行中"""
        new_alien = Alien(self)
        new_alien.x = x_position
        new_alien.rect.x = x_position
        new_alien.rect.y = y_position
        self.aliens.add(new_alien)

    def _check_fleet_edges(self):
        """在有外星人到达边缘是采取相应措施"""
        for alien in self.aliens.sprites():
            if alien.check_edges():
                self._change_fleet_direction()
                self._fleet_move_down()
                break

    def _check_aliens_bottom(self):
        """检查是否有外星人到达了屏幕的下边缘"""
        for alien in self.aliens.sprites():
            if alien.rect.bottom >= self.settings.screen_height:
                #像飞船被撞到一样处理
                self._ship_hit()
                break

    def _change_fleet_direction(self):
        """改变外星舰队的方向"""
        self.settings.fleet_direction *= -1

    def _fleet_move_down(self):
        """将整个外星舰队向下移动"""
        for alien in self.aliens.sprites():
            alien.rect.y += self.settings.fleet_drop_speed

    def _update_screen(self):
         """更新屏幕上的图像，并切换到新屏幕"""
         self.screen.fill(self.settings.bg_color)
         for bullet in self.bullets.sprites():
            bullet.draw_bullet()
         self.ship.blitme()
         self.aliens.draw(self.screen)
         self.sb.show_score()
         self.sb.show_lever()
         self.sb.show_ships_left()

         #如果游戏处于非活动状态,就绘制Play按钮
         if not self.game_active:
             self.play_button.draw_button()
         if self.game_active and self.game_pause:
            self.go_on_buttun.draw_button()
         pygame.display.flip()

    def _ship_hit(self):
        """响应飞船和外星人的碰撞"""
        self._update_screen()
        self.audio.play_ship_alien_collision()
        #将ships_left减1并更新记分牌
        self.stats.ships_left -= 1
        self.sb.prep_ships_left()
        if self.stats.ships_left > 0:
            #清空外星人列表和子弹列表
            self.bullets.empty()
            self.aliens.empty()
            #创建一个新的外星舰队,并将飞船放到屏幕底部的中央
            self._create_fleet()
            self.ship.center_ship()
            #暂停
            sleep(1)
        else:
            self.game_active =False
            pygame.mouse.set_visible(True)

if __name__ == "__main__":
        #判断模块是否是被直接运行
        ai = AlienInvasion()
        ai.run_game()