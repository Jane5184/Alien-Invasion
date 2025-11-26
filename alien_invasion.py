import sys
from time import sleep, time  # 导入time
import pygame
from settings import Settings
from game_stats import GameStats
from scoreboard import Scoreboard
from button import Button
from ship import Ship
from bullet import Bullet
from alien import Alien
from explosion import Explosion  
from ultimate import UltimateBeam  

class AlienInvasion:
    """Overall class to manage game assets and behavior."""

    def __init__(self):
        """Initialize the game, and create game resources."""
        pygame.init()
        self.clock = pygame.time.Clock()
        self.settings = Settings()

        self.screen = pygame.display.set_mode(
            (self.settings.screen_width, self.settings.screen_height))
        pygame.display.set_caption("Alien Invasion")

        # Create an instance to store game statistics and scoreboard
        self.stats = GameStats(self)
        self.sb = Scoreboard(self)

        self.ship = Ship(self)
        self.bullets = pygame.sprite.Group()
        self.aliens = pygame.sprite.Group()
        self.explosions = pygame.sprite.Group()
        self.ultimates = pygame.sprite.Group()  # 大招组

        self._create_fleet()

        # Start game in inactive state
        self.game_active = False

        # Make the Play button
        self.play_button = Button(self, "Play")

        # 大招相关变量
        self.last_ultimate_time = 0
        self.ultimate_active = False
        self.ultimate_start_time = 0

    def run_game(self):
        """Start the main loop for the game."""
        while True:
            self._check_events()

            if self.game_active:
                self.ship.update()
                self._update_bullets()
                self._update_ultimate()  # 更新大招
                self._update_aliens()

            self._update_screen()
            self.clock.tick(60)

    def _check_events(self):
        """Respond to keypresses and mouse events."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                self._check_keydown_events(event)
            elif event.type == pygame.KEYUP:
                self._check_keyup_events(event)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                self._check_play_button(mouse_pos)

    def _check_play_button(self, mouse_pos):
        """Start a new game when the player clicks Play."""
        button_clicked = self.play_button.rect.collidepoint(mouse_pos)
        if button_clicked and not self.game_active:
            # Reset game settings
            self.settings.initialize_dynamic_settings()

            # Reset game statistics
            self.stats.reset_stats()
            self.sb.prep_score()
            self.sb.prep_level()
            self.sb.prep_ships()
            self.game_active = True

            # Clear remaining bullets and aliens
            self.bullets.empty()
            self.aliens.empty()

            # Create new fleet and center ship
            self._create_fleet()
            self.ship.center_ship()

            # Hide mouse cursor
            pygame.mouse.set_visible(False)

    def _check_keydown_events(self, event):
        """Respond to keypresses."""
        if event.key == pygame.K_RIGHT:
            self.ship.moving_right = True
        elif event.key == pygame.K_LEFT:
            self.ship.moving_left = True
        if event.key == pygame.K_ESCAPE:  # 用ESC退出，避免Q键冲突
            sys.exit()
        elif event.key == pygame.K_SPACE:
            self._fire_bullet()
        elif event.key == pygame.K_q:  # Q键释放大招
            self._activate_ultimate()
        elif event.key == pygame.K_LSHIFT:  # Left Shift to activate shield
            self.ship.shield_active = True
        elif event.key == pygame.K_TAB:  # Tab to lock on alien
            self._lock_on_alien()

    def _activate_ultimate(self):
        """激活大招"""
        current_time = time() * 1000
        
        # 检查冷却
        if (current_time - self.last_ultimate_time > self.settings.ultimate_cooldown and 
            not self.ultimate_active):
            
            self.ultimate_active = True
            self.ultimate_start_time = current_time
            self.last_ultimate_time = current_time
            print("大招激活！")
    
    def _update_ultimate(self):
        """更新大招状态"""
        if self.ultimate_active:
            # 创建持续的激光束
            self.ultimates.add(UltimateBeam(self))
            
            # 检查大招持续时间
            current_time = time() * 1000
            if current_time - self.ultimate_start_time > self.settings.ultimate_duration:
                self.ultimate_active = False
                self.ultimates.empty()
        
        # 更新所有激光束
        self.ultimates.update()
        
        # 移除超出屏幕的激光束
        for ultimate in self.ultimates.copy():
            if ultimate.rect.left > self.settings.screen_width:
                self.ultimates.remove(ultimate)
        
        # 检测大招与外星人的碰撞
        collisions = pygame.sprite.groupcollide(
            self.ultimates, self.aliens, False, True)
        
        if collisions:
            for aliens in collisions.values():
                for alien in aliens:
                    # 处理被大招击中的外星人
                    self.stats.score += alien.points * 2  # 大招双倍得分
                    self.sb.prep_score()
                    self.sb.check_high_score()
    
    def _draw_ultimate_cooldown(self):
        """绘制大招冷却提示"""
        current_time = time() * 1000
        cooldown_remaining = max(0, self.settings.ultimate_cooldown - (current_time - self.last_ultimate_time))
        
        # 显示冷却时间
        font = pygame.font.SysFont(None, 36)
        if cooldown_remaining > 0:
            text = font.render(f"大招冷却: {int(cooldown_remaining/1000)}s", True, (255, 0, 0))
        else:
            text = font.render("大招就绪！(Q键)", True, (0, 255, 0))
        
        self.screen.blit(text, (10, 50))

    def _check_keyup_events(self, event):
        """Respond to key releases."""
        if event.key == pygame.K_RIGHT:
            self.ship.moving_right = False
        elif event.key == pygame.K_LEFT:
            self.ship.moving_left = False
        elif event.key == pygame.K_LSHIFT:
            self.ship.shield_active = False

    def _lock_on_alien(self):
        if self.aliens:
            # Find closest alien to ship
            ship_center = self.ship.rect.center
            closest_alien = None
            min_distance = float('inf')
            
            for alien in self.aliens:
                distance = pygame.math.Vector2(
                    alien.rect.centerx - ship_center[0],
                    alien.rect.centery - ship_center[1]
                ).length()
                
                if distance < min_distance:
                    min_distance = distance
                    closest_alien = alien
                    
            if closest_alien:
                closest_alien.locked = True

    def _fire_bullet(self):
        """Create a new bullet and add it to the bullets group."""
        if len(self.bullets) < self.settings.bullets_allowed:
            new_bullet = Bullet(self)
            self.bullets.add(new_bullet)

    def _update_bullets(self):
        """Update position of bullets and remove old ones."""
        # Update bullet positions
        self.bullets.update()

        # Remove bullets that have disappeared
        for bullet in self.bullets.copy():
            if bullet.rect.bottom <= 0:
                self.bullets.remove(bullet)

        self._check_bullet_alien_collisions()

    def _check_bullet_alien_collisions(self):
        """Check for bullet-alien collisions and handle them."""
        collisions = pygame.sprite.groupcollide(
                self.bullets, self.aliens, True, True)

        if collisions:
            for aliens in collisions.values():
                for alien in aliens:
                    self.stats.score += alien.points
                
            self.sb.prep_score()
            self.sb.check_high_score()

        if not self.aliens:
            # Destroy existing bullets and create new fleet
            self.bullets.empty()
            self._create_fleet()
            self.settings.increase_speed()

            # Increase level
            self.stats.level += 1
            self.sb.prep_level()

    def _ship_hit(self):
        """Respond to the ship being hit by an alien."""
        if self.stats.ships_left > 0:
            # Decrement ships_left and update scoreboard
            self.stats.ships_left -= 1
            self.sb.prep_ships()

            # Clear remaining bullets and aliens
            self.bullets.empty()
            self.aliens.empty()

            # Create new fleet and center ship
            self._create_fleet()
            self.ship.center_ship()

            # Pause
            sleep(0.5)
        else:
            self.game_active = False
            pygame.mouse.set_visible(True)

    def _update_aliens(self):
        """Check if fleet is at edge, then update positions."""
        self._check_fleet_edges()
        self.aliens.update()

        # Check for alien-ship collisions
        if pygame.sprite.spritecollideany(self.ship, self.aliens):
            self._ship_hit()

        # Check for aliens hitting bottom of screen
        self._check_aliens_bottom()

    def _check_aliens_bottom(self):
        """Check if any aliens have reached the bottom of the screen."""
        screen_rect = self.screen.get_rect()
        for alien in self.aliens.sprites():
            if alien.rect.bottom >= screen_rect.bottom:
                self._ship_hit()
                break

    def _create_fleet(self):
        """Create the fleet of aliens."""
        alien = Alien(self)
        alien_width, alien_height = alien.rect.size

        current_x, current_y = alien_width, alien_height
        while current_y < (self.settings.screen_height - 3 * alien_height):
            while current_x < (self.settings.screen_width - 2 * alien_width):
                self._create_alien(current_x, current_y)
                current_x += 2 * alien_width

            current_x = alien_width
            current_y += 2 * alien_height

    def _create_alien(self, x_position, y_position):
        """Create an alien and place it in the fleet."""
        new_alien = Alien(self)
        new_alien.x = x_position
        new_alien.rect.x = x_position
        new_alien.rect.y = y_position
        self.aliens.add(new_alien)

    def _check_fleet_edges(self):
        """Respond if any aliens have reached an edge."""
        for alien in self.aliens.sprites():
            if alien.check_edges():
                self._change_fleet_direction()
                break

    def _change_fleet_direction(self):
        """Drop the fleet and change direction."""
        for alien in self.aliens.sprites():
            alien.rect.y += self.settings.fleet_drop_speed
        self.settings.fleet_direction *= -1

    def _update_screen(self):
        """Update images on screen and flip to new screen."""
        self.screen.fill(self.settings.bg_color)
        
        # 绘制大招激光束
        for ultimate in self.ultimates:
            ultimate.draw_beam()
        
        # 绘制冷却提示
        self._draw_ultimate_cooldown()
        
        # Update and draw explosions
        self.explosions.update()
        for explosion in self.explosions:
            explosion.draw(self.screen)
            
        # Draw bullets
        for bullet in self.bullets.sprites():
            bullet.draw_bullet()
            
        # Draw ship and aliens
        self.ship.blitme()
        self.aliens.draw(self.screen)

        # Draw score information
        self.sb.show_score()

        # Draw play button if game is inactive
        if not self.game_active:
            self.play_button.draw_button()

        pygame.display.flip()  # 只调用一次flip()

if __name__ == '__main__':
    ai = AlienInvasion()
    ai.run_game()