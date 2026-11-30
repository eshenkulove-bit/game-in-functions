import os
import sys
import random
import pygame

pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Моя игра — Охота на монстров")
clock = pygame.time.Clock()
font = pygame.font.SysFont("arial", 24)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
pygame.mixer.music.load(os.path.join(BASE_DIR, "b19fd19cd041148.mp3"))
pygame.mixer.music.set_volume(0.3)
pygame.mixer.music.play(-1)
MONSTER_DAMAGE = 10
INVUL_FRAMES = 60

BORDER = 30
FIELD = pygame.Rect(BORDER, BORDER, WIDTH - 2 * BORDER, HEIGHT - 2 * BORDER)

def load_image(name):
    return pygame.image.load(os.path.join(BASE_DIR, name)).convert_alpha()

class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.speed = 5

        self.frames = [load_image("player_walk1.png"), load_image("player_walk2.png")]
        self.attack_image = load_image("player_attack.png")
        self.image = self.frames[0]

        self.attack_sound = pygame.mixer.Sound(os.path.join(BASE_DIR, "ef3950ba4011c8e.mp3"))
        self.attack_sound.set_volume(0.7)

        self.hurt_sound = pygame.mixer.Sound(os.path.join(BASE_DIR, "roblox-death-sound-effect.mp3"))
        self.hurt_sound.set_volume(0.7)

        self.current_frame = 0
        self.animation_speed = 0.15
        self.facing_left = False

        self.attacking = False
        self.attack_timer = 0
        self.score = 0

        self.max_hp = 100
        self.hp = self.max_hp
        self.invul_timer = 0

    def take_damage(self, amount):
        if self.invul_timer > 0:
            return
        self.hp = max(0, self.hp - amount)
        self.invul_timer = INVUL_FRAMES
        self.hurt_sound.play()     
    def start_attack(self):
        if not self.attacking:
            self.attacking = True
            self.attack_sound.play()
            self.attack_timer = 15

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.image.get_width(), self.image.get_height())

    def get_hurt_rect(self):
        return self.get_rect().inflate(-10, -10)

    def get_attack_rect(self):
        return self.get_rect().inflate(30, 30)

    def update(self, keys):
        is_moving = False

        if self.invul_timer > 0:
            self.invul_timer -= 1

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.x -= self.speed
            self.facing_left = True
            is_moving = True
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.x += self.speed
            self.facing_left = False
            is_moving = True
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.y -= self.speed
            is_moving = True
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.y += self.speed
            is_moving = True

        if self.attacking:
            self.image = self.attack_image
            self.attack_timer -= 1
            if self.attack_timer <= 0:
                self.attacking = False
        elif is_moving:
            self.current_frame += self.animation_speed
            if self.current_frame >= len(self.frames):
                self.current_frame = 0
            self.image = self.frames[int(self.current_frame)]
        else:
            self.image = self.frames[0]

        if self.x < FIELD.left:
            self.x = FIELD.left
        if self.x > FIELD.right - self.image.get_width():
            self.x = FIELD.right - self.image.get_width()
        if self.y < FIELD.top:
            self.y = FIELD.top
        if self.y > FIELD.bottom - self.image.get_height():
            self.y = FIELD.bottom - self.image.get_height()

    def draw(self, surface):
        if self.invul_timer > 0 and (self.invul_timer // 5) % 2 == 0:
            return
        img = self.image
        if self.facing_left:
            img = pygame.transform.flip(img, True, False)
        surface.blit(img, (self.x, self.y))


class Monster:
    image = None
    def __init__(self, avoid=None):
        if Monster.image is None:
            big = load_image("monster.png")
            Monster.image = pygame.transform.scale(big, (48, 66))

        w, h = Monster.image.get_size()
        for _ in range(50):
            self.x = random.randint(FIELD.left, FIELD.right - w)
            self.y = random.randint(FIELD.top, FIELD.bottom - h)
            if avoid is None or not self.get_rect().colliderect(avoid):
                break
        self.dx = random.choice([-3, -2, -1, 1, 2, 3])
        self.dy = random.choice([-3, -2, -1, 1, 2, 3])

    def get_rect(self):
        return pygame.Rect(self.x, self.y, Monster.image.get_width(), Monster.image.get_height())

    def update(self):
        if random.randint(1, 60) == 1:
            self.dx = random.choice([-3, -2, -1, 1, 2, 3])
            self.dy = random.choice([-3, -2, -1, 1, 2, 3])

        self.x += self.dx
        self.y += self.dy

        w, h = Monster.image.get_size()
        if self.x < FIELD.left or self.x > FIELD.right - w:
            self.dx = -self.dx
            self.x = max(FIELD.left, min(self.x, FIELD.right - w))
        if self.y < FIELD.top or self.y > FIELD.bottom - h:
            self.dy = -self.dy
            self.y = max(FIELD.top, min(self.y, FIELD.bottom - h))

    def draw(self, surface):
        surface.blit(Monster.image, (self.x, self.y))


def new_game():
    p = Player(WIDTH // 2, HEIGHT // 2)
    safe_zone = p.get_rect().inflate(160, 160)
    return p, [Monster(safe_zone) for _ in range(8)]


def draw_health_bar(surface, hp, max_hp):
    bar_w, bar_h = 200, 20
    x = WIDTH - BORDER - bar_w
    y = 5
    pygame.draw.rect(surface, (90, 30, 30), (x, y, bar_w, bar_h))
    pygame.draw.rect(surface, (60, 200, 60), (x, y, bar_w * hp / max_hp, bar_h))
    pygame.draw.rect(surface, (255, 255, 255), (x, y, bar_w, bar_h), 2)
    label = font.render(f"HP {hp}", True, (255, 255, 255))
    surface.blit(label, (x - label.get_width() - 10, 2))


def draw_button(surface, rect, text):
    if rect.collidepoint(pygame.mouse.get_pos()):
        color = (90, 110, 160)
    else:
        color = (60, 70, 100)
    pygame.draw.rect(surface, color, rect, border_radius=10)
    pygame.draw.rect(surface, (255, 255, 255), rect, 2, border_radius=10)
    label = font.render(text, True, (255, 255, 255))
    surface.blit(label, label.get_rect(center=rect.center))


big_font = pygame.font.SysFont("arial", 64)
play_button = pygame.Rect(0, 0, 220, 50)
play_button.center = (WIDTH // 2, HEIGHT // 2)
quit_button = pygame.Rect(0, 0, 220, 50)
quit_button.center = (WIDTH // 2, HEIGHT // 2 + 70)

player, monsters = new_game()
game_over = False
in_menu = True        

running = True
while running:
    clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if in_menu:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if play_button.collidepoint(event.pos):
                    player, monsters = new_game()
                    in_menu = False
                elif quit_button.collidepoint(event.pos):
                    running = False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                player, monsters = new_game()
                in_menu = False

        elif event.type == pygame.KEYDOWN:
            if game_over:
                if event.key == pygame.K_r:
                    player, monsters = new_game()
                    game_over = False
                elif event.key == pygame.K_m:
                    game_over = False
                    in_menu = True
            elif event.key == pygame.K_SPACE:
                player.start_attack()

    if not in_menu and not game_over:
        player.update(pygame.key.get_pressed())

        for monster in monsters:
            monster.update()

        if player.attacking:
            zone = player.get_attack_rect()
            for monster in monsters[:]:
                if zone.colliderect(monster.get_rect()):
                    monsters.remove(monster)
                    player.score += 1
                    monsters.append(Monster(player.get_rect().inflate(160, 160)))
        hurt_rect = player.get_hurt_rect()
        for monster in monsters:
            if hurt_rect.colliderect(monster.get_rect()):
                player.take_damage(MONSTER_DAMAGE)
                break

        if player.hp <= 0:
            game_over = True

    screen.fill((40, 44, 52))

    if in_menu:
        title = big_font.render("Охота на монстров", True, (255, 255, 255))
        screen.blit(title, title.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 130)))
        draw_button(screen, play_button, "Играть")
        draw_button(screen, quit_button, "Выход")
        hint = font.render("Стрелки / WASD — движение, Пробел — удар", True, (180, 180, 180))
        screen.blit(hint, hint.get_rect(center=(WIDTH // 2, HEIGHT - 60)))
    else:
        pygame.draw.rect(screen, (255, 255, 255), FIELD, 3)

        for monster in monsters:
            monster.draw(screen)
        player.draw(screen)

        text = font.render(f"Побеждено монстров: {player.score}   (Пробел — удар)", True, (255, 255, 255))
        screen.blit(text, (BORDER, 2))
        draw_health_bar(screen, player.hp, player.max_hp)

        if game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 160))
            screen.blit(overlay, (0, 0))
            title = big_font.render("Игра окончена", True, (255, 80, 80))
            info = font.render(f"Побеждено монстров: {player.score}   (R — заново, M — в меню)", True, (255, 255, 255))
            screen.blit(title, title.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 30)))
            screen.blit(info, info.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 30)))

    pygame.display.flip()

pygame.quit()
sys.exit()
