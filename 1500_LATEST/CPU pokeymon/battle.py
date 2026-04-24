import pygame
import random
import button

pygame.init()
clock = pygame.time.Clock()
fps = 60

# --- GAME SETTINGS ---
bottom_panel = 150
screen_width = 800
screen_height = 400 + bottom_panel
screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption('BrainRot GO - Map & Battle')

# --- MODES ---
MAP_MODE = "map"
BATTLE_MODE = "battle"
game_mode = MAP_MODE

# --- STAGE CONFIGURATION ---
STAGES = {
    1: {"bg": 'img/Background/bg1.png', "enemies": [('Sahur', 5, 20, 2)], "map_pos": (200, 200)},
    2: {"bg": 'img/Background/bg2.png', "enemies": [('Banani', 110, 25, 2)], "map_pos": (600, 300)}
}

# --- GLOBAL VARIABLES ---
current_stage = 1
current_player = 1
action_cooldown = 0
action_wait_time = 90
potion_effect = 30
game_over = 0 
CRIT_CHANCE = 0.15
MISS_CHANCE = 0.20
CRIT_MULTIPLIER = 2.0
just_exited_stage = False

font = pygame.font.SysFont('Fredoka', 30)
red, green, yellow, white = (255, 0, 0), (0, 255, 0), (255, 255, 0), (255, 255, 255)

# Load static images
panel_img = pygame.transform.scale(pygame.image.load('img/Panel/panel.png').convert_alpha(), (screen_width, bottom_panel))
potion_img = pygame.image.load('img/Icons/potion.png').convert_alpha()
victory_img = pygame.image.load('img/Icons/V.png').convert_alpha()
defeat_img = pygame.image.load('img/Icons/D.png').convert_alpha()
mark_img = pygame.image.load('img/Icons/mark.png').convert_alpha()
map_bg = pygame.transform.scale(pygame.image.load('img/Background/bg1.png').convert_alpha(), (screen_width, screen_height))

# --- CLASSES ---
class Player():
    def __init__(self, x, y, name, max_hp, strength, scale):
        self.name = name; self.max_hp = max_hp; self.hp = max_hp
        self.strength = strength; self.alive = True; self.potions = 3
        self.animation_list = []; self.frame_index = 0; self.action = 0
        self.update_time = pygame.time.get_ticks()
        for action in ['Idle', 'Attack', 'Hurt', 'Death']:
            temp = []
            for i in range(9):
                img = pygame.image.load(f'img/{self.name}/{action}/{i}.png').convert_alpha()
                img = pygame.transform.scale(img, (int(img.get_width() * scale), int(img.get_height() * scale)))
                temp.append(img)
            self.animation_list.append(temp)
        self.image = self.animation_list[0][0]; self.rect = self.image.get_rect(center=(x, y))

    def update(self):
        cooldown = 100
        self.image = self.animation_list[self.action][self.frame_index]
        if pygame.time.get_ticks() - self.update_time > cooldown:
            self.update_time = pygame.time.get_ticks(); self.frame_index += 1
        if self.frame_index >= len(self.animation_list[self.action]):
            if self.action == 3: self.frame_index = len(self.animation_list[self.action]) - 1
            else: self.idle()

    def idle(self): self.action = 0; self.frame_index = 0
    def attack(self, target):
        is_crit, is_miss, damage = check_attack_result(self.strength)
        if is_miss: damage_text_group.add(DamageText(target.rect.centerx, target.rect.y, "MISS", white))
        else:
            target.hp -= damage; target.hurt()
            if target.hp <= 0: target.hp = 0; target.alive = False; target.death()
            damage_text_group.add(DamageText(target.rect.centerx, target.rect.y, str(damage), yellow if is_crit else red))
        self.action = 1; self.frame_index = 0
    def hurt(self): self.action = 2; self.frame_index = 0
    def death(self): self.action = 3; self.frame_index = 0
    def draw(self): screen.blit(self.image, self.rect)

class HealthBar():
    def __init__(self, x, y, hp, max_hp): self.x = x; self.y = y; self.max_hp = max_hp
    def draw(self, hp):
        ratio = hp / self.max_hp if self.max_hp > 0 else 0
        pygame.draw.rect(screen, red, (self.x, self.y, 150, 20))
        pygame.draw.rect(screen, green, (self.x, self.y, 150 * ratio, 20))

class DamageText(pygame.sprite.Sprite):
    def __init__(self, x, y, text, color):
        super().__init__()
        self.image = font.render(text, True, color); self.rect = self.image.get_rect(center=(x, y)); self.counter = 0
    def update(self):
        self.rect.y -= 1; self.counter += 1
        if self.counter > 30: self.kill()

# --- ENGINE FUNCTIONS ---
def reset_player():
    centralian.hp = centralian.max_hp
    centralian.potions = 3
    centralian.alive = True
    centralian.idle()

def load_stage(stage_num, heal=False):
    global current_bg, enemy_list, game_over, current_player, action_cooldown, enemy_health_bars
    if heal: reset_player()
    enemy_list.clear()
    enemy_health_bars.clear()
    game_over = 0
    current_player = 1
    action_cooldown = 0
    bg_path = STAGES[stage_num]["bg"]
    current_bg = pygame.transform.scale(pygame.image.load(bg_path).convert_alpha(), (screen_width, 400))
    for i, (name, hp, str, scale) in enumerate(STAGES[stage_num]["enemies"]):
        e = Player(650 - (i * 150), 270, name, hp, str, scale)
        enemy_list.append(e)
        enemy_health_bars.append(HealthBar(550 - (i * 150), screen_height - bottom_panel + 40, e.hp, e.max_hp))

def check_attack_result(strength):
    if random.random() < MISS_CHANCE: return False, True, 0
    is_crit = random.random() < CRIT_CHANCE
    damage = strength + random.randint(-5, 5)
    if is_crit: damage = int(damage * CRIT_MULTIPLIER)
    return is_crit, False, damage

def draw_text(text, font, col, x, y):
    img = font.render(text, True, col)
    screen.blit(img, (x, y))
    return img.get_rect(topleft=(x, y)) # Return rect so we can check clicks on text

def draw_panel():
    screen.blit(panel_img, (0, screen_height - bottom_panel))
    draw_text(f'{centralian.name} HP: {centralian.hp}', font, red, 100, screen_height - bottom_panel + 10)
    for i, enemy in enumerate(enemy_list):
        draw_text(f'{enemy.name} HP: {enemy.hp}', font, red, 550 - (i * 150), screen_height - bottom_panel + 10)

# --- INITIALIZATION ---
damage_text_group = pygame.sprite.Group()
enemy_list = []
enemy_health_bars = []
current_bg = None
centralian = Player(180, 270, 'Player1', 100, 30, 0.2)
centralian_health_bar = HealthBar(100, screen_height - bottom_panel + 40, centralian.hp, centralian.max_hp)
potion_button = button.Button(145, screen_height - bottom_panel + 55, potion_img, 0.15)
map_player_rect = pygame.Rect(50, 50, 30, 30)

# --- MAIN LOOP ---
run = True
while run:
    clock.tick(fps)
    mouse_clicked = False
    for event in pygame.event.get():
        if event.type == pygame.QUIT: run = False
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1: mouse_clicked = True

    if game_mode == MAP_MODE:
        screen.blit(map_bg, (0, 0))
        key = pygame.key.get_pressed()
        if key[pygame.K_LEFT]: map_player_rect.x -= 5
        if key[pygame.K_RIGHT]: map_player_rect.x += 5
        if key[pygame.K_UP]: map_player_rect.y -= 5
        if key[pygame.K_DOWN]: map_player_rect.y += 5
        pygame.draw.rect(screen, yellow, map_player_rect)

        on_any_trigger = False
        for stage_id, info in STAGES.items():
            trigger_rect = pygame.Rect(info["map_pos"][0], info["map_pos"][1], 50, 50)
            pygame.draw.rect(screen, red, trigger_rect)
            if map_player_rect.colliderect(trigger_rect):
                on_any_trigger = True
                if not just_exited_stage:
                    current_stage = stage_id
                    load_stage(current_stage, heal=True)
                    game_mode = BATTLE_MODE
        
        if not on_any_trigger: just_exited_stage = False

    elif game_mode == BATTLE_MODE:
        screen.blit(current_bg, (0, 0))
        centralian.update(); centralian.draw()
        for e in enemy_list: e.update(); e.draw()
        damage_text_group.update(); damage_text_group.draw(screen)

        pos = pygame.mouse.get_pos()
        attack, potion = False, False
        hovering_over_enemy = False
        target = None
        
        if game_over == 0:
            for e in enemy_list:
                if e.rect.collidepoint(pos) and e.alive:
                    hovering_over_enemy = True
                    if mouse_clicked: attack = True; target = e

        if hovering_over_enemy:
            pygame.mouse.set_visible(False)
            mark_rect = mark_img.get_rect(center=pos)
            screen.blit(mark_img, mark_rect)
        else: pygame.mouse.set_visible(True)

        draw_panel()
        centralian_health_bar.draw(centralian.hp)
        for i, e in enumerate(enemy_list): enemy_health_bars[i].draw(e.hp)
        
        if current_player == 1 and game_over == 0:
            if potion_button.draw(screen): potion = True
            draw_text(str(centralian.potions), font, red, 200, screen_height - bottom_panel + 118)

        if game_over == 0:
            if centralian.alive:
                if current_player == 1:
                    action_cooldown += 1
                    if action_cooldown >= action_wait_time:
                        if attack and target: centralian.attack(target); current_player += 1; action_cooldown = 0
                        elif potion and centralian.potions > 0: 
                            centralian.hp += min(potion_effect, centralian.max_hp - centralian.hp)
                            centralian.potions -= 1; current_player += 1; action_cooldown = 0
            else: game_over = -1
            for e in enemy_list:
                if current_player == 2 and e.alive:
                    action_cooldown += 1
                    if action_cooldown >= action_wait_time: e.attack(centralian); current_player = 1; action_cooldown = 0
            if all(not e.alive for e in enemy_list): game_over = 1

        # --- END GAME TEXT (No background) ---
        if game_over != 0:
            if game_over == 1:
                screen.blit(victory_img, (screen_width // 2 - 100, 50))
                # Text Position (Modify x and y to change where it sits)
                text_rect = draw_text("RETURN TO MAP", font, white, 330, 100)
                if text_rect.collidepoint(pos) and mouse_clicked:
                    game_mode = MAP_MODE
                    just_exited_stage = True
                    map_player_rect.x += 60 

            elif game_over == -1:
                screen.blit(defeat_img, (screen_width // 2 - 100, 50))
                # Text Position
                text_rect = draw_text("RETRY STAGE", font, white, 330, 100)
                if text_rect.collidepoint(pos) and mouse_clicked:
                    load_stage(current_stage, heal=True)

    pygame.display.update()
pygame.quit()