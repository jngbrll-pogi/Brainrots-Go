import pygame
import random
import os

# --- CONSTANTS ---
BATTLE_MODE = "battle"
ALLY_SELECT_MODE = "select"

red, green, yellow, white, blue, black = (255, 0, 0), (0, 255, 0), (255, 255, 0), (255, 255, 255), (0, 0, 255), (0, 0, 0)
IMG_BASE_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "Assets", "img"))

CRIT_CHANCE = 0.15
MISS_CHANCE = 0.20
CRIT_MULTIPLIER = 2.0

STAGES = {
    1: {"bg": "...", "enemies": [('Sahur', 50, 20)], "types": ["Object"]},
    2: {"bg": "...", "enemies": [('Banani', 80, 25)], "types": ["Food", "Animal"]},
    3: {"bg": "...", "enemies": [('Ballerina', 100, 30)], "types": ["Food", "Chaos"]},
    4: {"bg": "...", "enemies": [('Larila', 120, 35)], "types": ["Nature", "Animal"]},
    5: {"bg": "...", "enemies": [('BrrBrr', 140, 40)], "types": ["Nature"]},
    6: {"bg": "...", "enemies": [('Assassino', 160, 45)], "types": ["Food"]},
    7: {"bg": "...", "enemies": [('Tralala', 180, 50)], "types": ["Animal"]},
    8: {"bg": "...", "enemies": [('Bombi', 300, 55)], "types": ["Animal", "Chaos"]},
    9: {"bg": "...", "enemies": [('VILLAIN_Assassino', 100, 30), ('VILLAIN_BrrBrr', 100, 30), ('VILLAIN_Ballerina', 100, 30), ('VILLAIN_Larila', 100, 30), ('PROF_GAB_CORE', 400, 65)], "types": ["Chaos", "Object"]}
}

class Player():
    def __init__(self, x, y, name, max_hp, strength, scale, current_hp=None, flip=False, level=1, p_types=None):
        self.p_types = p_types if p_types else ["Object"] # Default to Object for Alex
        # ... rest of your init ...
        self.name = name; self.max_hp = max_hp; self.level = level
        self.hp = current_hp if current_hp is not None else max_hp
        self.strength = strength; self.scale = scale; self.flip = flip
        self.alive = True; self.potions = 3
        self.visible = False 
        self.animation_list = []; self.frame_index = 0; self.action = 0 
        self.update_time = pygame.time.get_ticks()
        
        for action in ['Idle', 'Attack', 'Hurt', 'Death']:
            temp = []
            for i in range(9):
                try:
                    img_path = os.path.join(IMG_BASE_PATH, self.name, action, f'{i}.png')
                    img = pygame.image.load(img_path).convert_alpha()
                    img = pygame.transform.scale(img, (int(img.get_width() * scale), int(img.get_height() * scale)))
                    if self.flip: img = pygame.transform.flip(img, True, False)
                    temp.append(img)
                except: break 
            self.animation_list.append(temp)
        
        if not self.animation_list[0]:
            s = pygame.Surface((50, 50)); s.fill((255,0,0))
            self.animation_list = [[s], [s], [s], [s]]

        self.image = self.animation_list[0][0]
        self.rect = self.image.get_rect(center=(x, y))

    def update(self):
        if not self.visible: return
        cooldown = 100
        self.image = self.animation_list[self.action][self.frame_index]
        if pygame.time.get_ticks() - self.update_time > cooldown:
            self.update_time = pygame.time.get_ticks(); self.frame_index += 1
        if self.frame_index >= len(self.animation_list[self.action]):
            if self.action == 3: self.frame_index = len(self.animation_list[self.action]) - 1
            else: self.idle()

    def idle(self): self.action = 0; self.frame_index = 0
    def hurt(self): self.action = 2; self.frame_index = 0
    def death(self): self.action = 3; self.frame_index = 0
    
    def attack(self, target, damage_group):
        # --- THE TACTICAL TYPE CHART ---
        # "X": [list of types X beats]
        type_logic = {
            "Nature": ["Chaos"],
            "Chaos": ["Food", "Animal", "Object"],
            "Object": ["Food"],
            "Food": ["Animal"],
            "Animal": ["Nature"]
        }

        multiplier = 1.0
        
        # Check every type the attacker has against every type the target has
        for a_type in self.p_types:
            for t_type in target.p_types:
                if t_type in type_logic.get(a_type, []):
                    multiplier *= 1.5 # Super Effective!
                elif a_type in type_logic.get(t_type, []):
                    multiplier *= 0.7 # Not Very Effective...

        # Apply damage
        is_miss = random.random() < MISS_CHANCE
        if is_miss:
            damage_group.add(DamageText(target.rect.centerx, target.rect.y, "MISS", white))
        else:
            damage = int((self.strength + random.randint(-5, 5)) * multiplier)
            
            # Critical Hit check
            is_crit = random.random() < CRIT_CHANCE
            if is_crit: damage = int(damage * CRIT_MULTIPLIER)
            
            target.hp -= damage
            target.hurt()
            
            # Show "Super Effective" or "Weak" messages
            if multiplier > 1.1:
                damage_group.add(DamageText(target.rect.centerx, target.rect.y - 40, "SUPER EFFECTIVE!", yellow))
            elif multiplier < 0.9:
                damage_group.add(DamageText(target.rect.centerx, target.rect.y - 40, "NOT EFFECTIVE...", (150, 150, 150)))

            text_color = (255, 215, 0) if is_crit else red
            damage_group.add(DamageText(target.rect.centerx, target.rect.y, str(damage), text_color))
            
            if target.hp <= 0:
                target.hp = 0; target.alive = False; target.death()
        
        self.action = 1; self.frame_index = 0

    def draw(self, screen):
        if self.visible: screen.blit(self.image, self.rect)

class HealthBar():
    def __init__(self, x, y, hp, max_hp, name="", level=1):
        self.x = x; self.y = y; self.max_hp = max_hp; self.name = name; self.level = level
        
    def draw(self, screen, hp, level, font, exp=0, max_exp=0, is_player=False):
        box_rect = pygame.Rect(self.x, self.y, 260, 70)
        pygame.draw.rect(screen, (248, 248, 216), box_rect, border_radius=8) 
        pygame.draw.rect(screen, (80, 80, 88), box_rect, width=4, border_radius=8) 

        name_img = font.render(self.name.upper(), True, (64, 64, 64))
        screen.blit(name_img, (self.x + 15, self.y + 10))
        
        lv_img = font.render(f"Lv{level}", True, (64, 64, 64)) 
        screen.blit(lv_img, (self.x + 190, self.y + 10))

        pygame.draw.rect(screen, (64, 64, 64), (self.x + 35, self.y + 40, 200, 14), border_radius=4)
        pygame.draw.rect(screen, (200, 200, 200), (self.x + 37, self.y + 42, 196, 10), border_radius=2)
        
        ratio = hp / self.max_hp if self.max_hp > 0 else 0
        hp_fill_color = (88, 208, 128) if ratio > 0.5 else (248, 224, 56) if ratio > 0.2 else (248, 88, 56)
        if ratio > 0:
            pygame.draw.rect(screen, hp_fill_color, (self.x + 37, self.y + 42, int(196 * ratio), 10), border_radius=2)

        if is_player and max_exp > 0:
            exp_ratio = min(1.0, exp / max_exp)
            pygame.draw.rect(screen, (40, 120, 255), (self.x + 37, self.y + 55, int(196 * exp_ratio), 4), border_radius=2)

class DamageText(pygame.sprite.Sprite):
    def __init__(self, x, y, text, color):
        super().__init__()
        font = pygame.font.SysFont('Fredoka', 30)
        self.image = font.render(text, True, color); self.rect = self.image.get_rect(center=(x, y)); self.counter = 0
    def update(self):
        self.rect.y -= 1; self.counter += 1
        if self.counter > 30: self.kill()

class BattleSystem():
    def __init__(self, screen):
        self.screen = screen
        self.screen_width = screen.get_width()
        self.screen_height = screen.get_height()
        self.bottom_panel = 150
        
        self.font = pygame.font.SysFont('Fredoka', 30)
        self.small_font = pygame.font.SysFont('Fredoka', 20) # Used for HP numbers in menu
        self.mark_img = pygame.image.load(os.path.join(IMG_BASE_PATH, 'Icons', 'mark.png')).convert_alpha()
        
        self.captured_enemies = []
        self.damage_text_group = pygame.sprite.Group()
        self.reset_battle_state()

    def reset_battle_state(self):
        self.game_mode = BATTLE_MODE
        self.enemy_list = []
        self.enemy_health_bars = []
        self.active_ally = None
        self.ally_health_bar = None
        self.current_player = 1
        self.action_cooldown = 0
        self.action_wait_time = 90
        self.game_over = 0
        self.spawn_timer = 0
        self.dialogue_active = True
        self.dialogue_index = 0
        self.dialogue_text = ""
        
        self.centralian = Player(200, 500, 'Player1', 100, 30, 0.4)
        self.centralian_health_bar = HealthBar(self.screen_width - 300, self.screen_height - self.bottom_panel - 110, 100, 100, "Alex")

    def start_battle(self, stage_num):
        self.reset_battle_state()
        
        # ==========================================
        # 1. ROSTER LOADER (Pulls Types for loaded saves)
        # ==========================================
        if stage_num > 1 and not self.captured_enemies:
            for s in range(1, stage_num):
                past_enemy = STAGES[s]['enemies'][0]
                past_types = STAGES[s].get('types', ["Object"]) # TACTICAL ADDITION
                try:
                    icon_path = os.path.join(IMG_BASE_PATH, past_enemy[0], 'Idle', '0.png')
                    icon = pygame.transform.scale(pygame.image.load(icon_path).convert_alpha(), (60, 60))
                except:
                    icon = pygame.Surface((60, 60)); icon.fill((255,0,0))
                
                self.captured_enemies.append({
                    "name": past_enemy[0], 
                    "max_hp": past_enemy[1], 
                    "hp": past_enemy[1], 
                    "strength": past_enemy[2], 
                    "icon": icon,
                    "p_types": past_types # TACTICAL ADDITION
                })

        # ==========================================
        # 2. THE BETRAYAL: RANDOMIZED ORDER 66
        # ==========================================
        if stage_num == 8:
            self.dialogue_text = "PROF. GAB: 'Protocol 66... ACTIVATE! Thank you for the data, Alex.'"
            total_allies = len(self.captured_enemies)
            num_to_corrupt = total_allies // 2
            all_indices = list(range(total_allies))
            betrayal_list = random.sample(all_indices, num_to_corrupt)
            
            for i in all_indices:
                # FIX: Restore units from previous corruption attempts so it's not cumulative
                if self.captured_enemies[i]['name'].startswith("CORRUPTED_"):
                    self.captured_enemies[i]['name'] = self.captured_enemies[i]['name'].replace("CORRUPTED_", "")
                    # Only heal if they were at 0 HP (likely from previous betrayal or death)
                    if self.captured_enemies[i]['hp'] <= 0:
                        self.captured_enemies[i]['hp'] = self.captured_enemies[i]['max_hp']

                if i in betrayal_list:
                    self.captured_enemies[i]['hp'] = 0
                    self.captured_enemies[i]['name'] = "CORRUPTED_" + self.captured_enemies[i]['name']
        
        stage_data = STAGES[stage_num]

        # ==========================================
        # 3. BACKGROUND & CAMERA SETUP
        # ==========================================
        bg_height = self.screen_height - self.bottom_panel
        self.current_bg = pygame.Surface((self.screen_width, bg_height))
        top_color = (140, 155, 145)
        bot_color = (40, 55, 45)
        for y in range(bg_height):
            ratio = y / bg_height
            r = int(top_color[0] * (1 - ratio) + bot_color[0] * ratio)
            g = int(top_color[1] * (1 - ratio) + bot_color[1] * ratio)
            b = int(top_color[2] * (1 - ratio) + bot_color[2] * ratio)
            pygame.draw.line(self.current_bg, (r, g, b), (0, y), (self.screen_width, y))

        self.p_target_x, self.p_target_y = 150, self.screen_height - 220
        self.b_target_x, self.b_target_y = self.screen_width - 250, 250

        # ==========================================
        # 4. SUMMON ALLY (Applies Types to Alex or Brainrot)
        # ==========================================
        if self.captured_enemies:
            best_ally = self.captured_enemies[-1]
            # Use the types saved in the roster (defaults to Object if missing)
            ally_types = best_ally.get('p_types', ["Object"])
            
            self.active_ally = Player(self.p_target_x, self.p_target_y, best_ally["name"], best_ally["max_hp"], best_ally["strength"], 2.5, current_hp=best_ally["hp"], flip=True, level=stage_num-1, p_types=ally_types)
            self.active_ally.rect.midbottom = (self.p_target_x, self.p_target_y + 20)
            self.centralian.visible = False
            self.active_ally.visible = True
            
            self.ally_health_bar = HealthBar(self.screen_width - 300, self.screen_height - self.bottom_panel - 110, self.active_ally.hp, self.active_ally.max_hp, best_ally["name"], level=stage_num-1)
            self.active_fighter_name = best_ally["name"]
        else:
            self.centralian.visible = True
            self.centralian.rect.midbottom = (self.p_target_x, self.p_target_y + 20)
            self.active_fighter_name = self.centralian.name
            # Alex is always Object type
            self.centralian.p_types = ["Object"]

        # ==========================================
        # 5. SPAWN ENEMY (Applies Types from STAGES)
        # ==========================================
        e_types = stage_data.get('types', ["Object"]) 
        
        for i, (enemy_name, e_hp, e_str) in enumerate(stage_data['enemies']):
            # Offset enemies horizontally so they don't overlap
            spawn_x = self.b_target_x - (i * 80)
            spawn_y = self.b_target_y + (i * 30)
            
            e = Player(spawn_x, spawn_y, enemy_name, e_hp, e_str, 2.5, level=stage_num, p_types=e_types)
            e.rect.midbottom = (spawn_x, spawn_y + 20)
            self.enemy_list.append(e)
            
            # Stagger health bars
            self.enemy_health_bars.append(HealthBar(40, 40 + (i * 80), e.hp, e.max_hp, enemy_name, level=stage_num))
        
        main_enemy = stage_data['enemies'][-1][0] # Focus on the last one (usually the boss)
        self.dialogue_text = f"Anomalous {main_enemy} detected!"

    def update(self, mouse_pos, mouse_clicked):
        self.screen.blit(self.current_bg, (0, 0))
        
        b_plat = pygame.Rect(0, 0, 260, 70)
        b_plat.center = (self.b_target_x, self.b_target_y + 10)
        pygame.draw.ellipse(self.screen, (20, 40, 20), b_plat.move(0, 8))
        pygame.draw.ellipse(self.screen, (80, 140, 80), b_plat)
        pygame.draw.ellipse(self.screen, (100, 160, 100), b_plat.inflate(-20, -10))
        
        p_plat = pygame.Rect(0, 0, 320, 90)
        p_plat.center = (self.p_target_x, self.p_target_y + 10)
        pygame.draw.ellipse(self.screen, (20, 40, 20), p_plat.move(0, 8))
        pygame.draw.ellipse(self.screen, (80, 140, 80), p_plat)
        pygame.draw.ellipse(self.screen, (100, 160, 100), p_plat.inflate(-20, -10))

        self.spawn_timer += 1
        if self.spawn_timer > 60:
            for e in self.enemy_list: e.visible = True

        if not self.active_ally: 
            self.centralian.update()
            self.centralian.draw(self.screen)
        else: 
            self.active_ally.update()
            self.active_ally.draw(self.screen)
            # FIX: Sync HP so dead allies stay dead!
            for d in self.captured_enemies:
                if d['name'] == self.active_ally.name:
                    d['hp'] = self.active_ally.hp
        
        for e in self.enemy_list: e.update(); e.draw(self.screen)

        if self.game_mode == BATTLE_MODE:
            return self.draw_battle_ui(mouse_pos, mouse_clicked)
        elif self.game_mode == ALLY_SELECT_MODE:
            self.draw_ally_selection(mouse_pos, mouse_clicked)
            return "running"

    def draw_battle_ui(self, pos, clicked):
        panel_y = self.screen_height - self.bottom_panel
        
        blue_box = pygame.Rect(10, panel_y, self.screen_width * 0.7, self.bottom_panel - 10)
        white_box = pygame.Rect(self.screen_width * 0.7 + 20, panel_y, self.screen_width * 0.3 - 30, self.bottom_panel - 10)
        
        pygame.draw.rect(self.screen, (44, 82, 100), blue_box) 
        pygame.draw.rect(self.screen, (220, 150, 80), blue_box, width=4) 
        
        if not self.dialogue_active and self.game_over == 0:
            pygame.draw.rect(self.screen, (255, 255, 255), white_box)
            pygame.draw.rect(self.screen, (100, 80, 120), white_box, width=4) 

        self.damage_text_group.update()
        self.damage_text_group.draw(self.screen)

        if self.dialogue_active:
            if self.dialogue_index < len(self.dialogue_text): self.dialogue_index += 0.5
            current_msg = self.dialogue_text[:int(self.dialogue_index)]
            self.screen.blit(self.font.render(current_msg, True, white), (40, panel_y + 40))
            
            if clicked and self.dialogue_index >= len(self.dialogue_text):
                self.dialogue_active = False

        elif self.game_over == 0:
            if self.active_ally: 
                self.ally_health_bar.draw(self.screen, self.active_ally.hp, self.active_ally.level, self.font)
            else: 
                self.centralian_health_bar.draw(self.screen, self.centralian.hp, self.centralian.level, self.font, self.centralian.exp, self.centralian.max_exp, is_player=True)

            hovering = False; target = None
            for i, e in enumerate(self.enemy_list):
                if e.alive:
                    self.enemy_health_bars[i].draw(self.screen, e.hp, e.level, self.font)
                    if e.rect.collidepoint(pos):
                        hovering = True; target = e

            if hovering:
                pygame.mouse.set_visible(False)
                self.screen.blit(self.mark_img, self.mark_img.get_rect(center=pos))
            else: pygame.mouse.set_visible(True)

            active_char = self.active_ally if self.active_ally else self.centralian

            if self.current_player == 1: 
                self.screen.blit(self.font.render("What will", True, white), (40, panel_y + 30))
                self.screen.blit(self.font.render(f"{self.active_fighter_name.upper()} do?", True, white), (40, panel_y + 70))

                menu_x = self.screen_width * 0.7 + 50
                fight_rect = self.draw_text("FIGHT", self.font, black, menu_x, panel_y + 30)
                bag_rect = self.draw_text("BAG", self.font, black, menu_x + 120, panel_y + 30)
                poke_rect = self.draw_text("CPU-MON", self.font, black, menu_x, panel_y + 80)
                run_rect = self.draw_text("RUN", self.font, black, menu_x + 120, panel_y + 80)

                if fight_rect.collidepoint(pos): self.draw_text("▶", self.font, black, menu_x - 20, panel_y + 30)
                elif bag_rect.collidepoint(pos): self.draw_text("▶", self.font, black, menu_x + 100, panel_y + 30)
                elif poke_rect.collidepoint(pos): self.draw_text("▶", self.font, black, menu_x - 20, panel_y + 80)
                elif run_rect.collidepoint(pos): self.draw_text("▶", self.font, black, menu_x + 100, panel_y + 80)

                if clicked:
                    if fight_rect.collidepoint(pos):
                        # Use the target we identified in the hover loop above!
                        target_to_hit = target
                        if not target_to_hit:
                            alive_enemies = [e for e in self.enemy_list if e.alive]
                            if alive_enemies: target_to_hit = alive_enemies[0]
                            
                        if target_to_hit:
                            active_char.attack(target_to_hit, self.damage_text_group)
                            if not target_to_hit.alive: self.capture_enemy(target_to_hit)
                            self.current_player = 2
                            self.action_cooldown = 0 
                            
                    elif bag_rect.collidepoint(pos) and self.centralian.potions > 0:
                        active_char.hp = min(active_char.max_hp, active_char.hp + 30)
                        self.centralian.potions -= 1
                        self.current_player = 2
                        self.action_cooldown = 0
                        
                    elif poke_rect.collidepoint(pos):
                        self.game_mode = ALLY_SELECT_MODE
                        
                    elif run_rect.collidepoint(pos):
                        return "fled"
                            
            elif self.current_player == 2: 
                self.action_cooldown += 1
                if self.action_cooldown >= self.action_wait_time:
                    alive_enemies = [e for e in self.enemy_list if e.alive]
                    if alive_enemies:
                        random.choice(alive_enemies).attack(active_char, self.damage_text_group)
                        self.current_player = 1; self.action_cooldown = 0
                    else: self.game_over = 1
            
            # --- ZOMBIE ALLY FIX ---
            if not active_char.alive:
                if active_char == self.centralian:
                    self.game_over = -1 
                else:
                    for d in self.captured_enemies:
                        if d['name'] == self.active_ally.name: d['hp'] = 0
                    self.active_ally = None
                    self.centralian.visible = True
                    self.active_fighter_name = self.centralian.name
                    self.current_player = 1
                    self.action_cooldown = 0

        if self.game_over != 0:
            pygame.mouse.set_visible(True)
            if self.game_over == 1: return "victory"
            elif self.game_over == -1: return "defeat"
                
        return "running"

    def draw_ally_selection(self, pos, clicked):
        # --- NEW POKEMON PARTY UI ---
        # Dark grassy background
        self.screen.fill((50, 110, 80)) 
        
        # White inner panel
        panel_rect = pygame.Rect(20, 20, self.screen_width - 40, self.screen_height - 40)
        pygame.draw.rect(self.screen, (248, 248, 248), panel_rect, border_radius=15)
        pygame.draw.rect(self.screen, (100, 150, 100), panel_rect, width=6, border_radius=15)
        
        self.draw_text("CHOOSE A BRAINROT", self.font, (80,80,80), 50, 40)
        
        # Fight Alone Button
        skip_rect = pygame.Rect(self.screen_width - 320, 40, 260, 40)
        skip_color = (200, 200, 200) if not skip_rect.collidepoint(pos) else (150, 150, 150)
        pygame.draw.rect(self.screen, skip_color, skip_rect, border_radius=10)
        self.draw_text(f"ALONE ({self.centralian.hp} HP)", self.font, black, skip_rect.x + 20, skip_rect.y + 5)
        
        if skip_rect.collidepoint(pos) and clicked: 
            self.active_ally = None
            self.centralian.visible = True
            self.centralian.rect.midbottom = (self.p_target_x, self.p_target_y + 20)
            self.active_fighter_name = self.centralian.name
            self.game_mode = BATTLE_MODE

        # Draw the Roster Slots
        for i, data in enumerate(self.captured_enemies):
            col, row = i % 2, i // 2 # 2 columns
            x_pos, y_pos = 60 + (col * 420), 120 + (row * 100)
            rect = pygame.Rect(x_pos, y_pos, 400, 80)
            
            is_dead = data['hp'] <= 0
            is_hover = rect.collidepoint(pos)
            
            # Slot Colors
            if is_dead:
                bg_color = (255, 180, 180); border_color = (200, 50, 50)
            elif is_hover:
                bg_color = (180, 220, 255); border_color = (50, 100, 200)
            else:
                bg_color = (220, 240, 220); border_color = (100, 150, 100)
                
            pygame.draw.rect(self.screen, bg_color, rect, border_radius=40)
            pygame.draw.rect(self.screen, border_color, rect, width=4, border_radius=40)
            
            # Mini Sprite Icon
            if "icon" in data:
                bounce = -5 if is_hover and not is_dead and (pygame.time.get_ticks() // 200) % 2 == 0 else 0
                self.screen.blit(data["icon"], (x_pos + 15, y_pos + 10 + bounce))

            # Text
            name_col = (100, 0, 0) if is_dead else (0, 0, 0)
            self.draw_text(data['name'], self.font, name_col, x_pos + 90, y_pos + 10)
            self.draw_text(f"Lv{i+1}", self.font, (50, 50, 50), x_pos + 320, y_pos + 10)
            
            # Mini HP Bar
            hp_bar_rect = pygame.Rect(x_pos + 90, y_pos + 45, 200, 12)
            pygame.draw.rect(self.screen, (100, 100, 100), hp_bar_rect, border_radius=3)
            pygame.draw.rect(self.screen, (220, 220, 220), hp_bar_rect.inflate(-4,-4), border_radius=3)
            
            ratio = data['hp'] / data['max_hp'] if data['max_hp'] > 0 else 0
            if ratio > 0:
                fill_color = (88, 208, 128) if ratio > 0.5 else (248, 224, 56) if ratio > 0.2 else (248, 88, 56)
                pygame.draw.rect(self.screen, fill_color, (x_pos + 92, y_pos + 47, int(196 * ratio), 8), border_radius=2)
                
            # HP Numbers
            hp_txt = self.small_font.render(f"{data['hp']}/{data['max_hp']}", True, (50,50,50))
            self.screen.blit(hp_txt, (x_pos + 300, y_pos + 40))
            
            # Swap Logic
            if rect.collidepoint(pos) and clicked and not is_dead:
                self.active_ally = Player(self.p_target_x, self.p_target_y, data["name"], data["max_hp"], data["strength"], 2.5, data["hp"], flip=True, level=i+1)
                self.active_ally.rect.midbottom = (self.p_target_x, self.p_target_y + 20)
                self.active_ally.visible = True
                self.centralian.visible = False
                
                self.ally_health_bar = HealthBar(self.screen_width - 300, self.screen_height - self.bottom_panel - 110, self.active_ally.hp, self.active_ally.max_hp, data["name"], level=i+1)
                self.active_fighter_name = data["name"]
                self.game_mode = BATTLE_MODE

    def capture_enemy(self, enemy):
        # VILLAIN FIX: Don't capture units that belong to the Professor's army!
        if enemy.name.startswith("VILLAIN_") or enemy.name.startswith("PROF_"):
            return
            
        if not any(d['name'] == enemy.name for d in self.captured_enemies):
            # --- THE ACTUAL ICON LOGIC ---
            try:
                # Grab the first frame of the idle animation and scale it to 60x60 for the menu
                icon = pygame.transform.scale(enemy.animation_list[0][0], (60, 60))
            except Exception as e:
                print(f"Icon error: {e}")
                # Fallback: Create a small red box if the image fails to load
                icon = pygame.Surface((60, 60))
                icon.fill((255, 0, 0))
                
            self.captured_enemies.append({
                "name": enemy.name, 
                "max_hp": enemy.max_hp, 
                "hp": enemy.max_hp, 
                "strength": enemy.strength, 
                "icon": icon,
                "p_types": enemy.p_types # Save the types for the Type System!
            })

    def draw_text(self, text, font, col, x, y):
        img = font.render(text, True, col)
        self.screen.blit(img, (x, y))
        return img.get_rect(topleft=(x, y))