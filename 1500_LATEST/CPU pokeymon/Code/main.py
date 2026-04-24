import pygame
import sys
import os
import settings
import settings_ui  
from map import World
from player import Player
from battle import BattleSystem 
import random
import math
import json

# ==========================================
# CHUNK 1: GAME ENGINE SETUP & PATHS
# ==========================================
pygame.init()
screen = pygame.display.set_mode((settings.WINDOW_WIDTH, settings.WINDOW_HEIGHT))
pygame.display.set_caption("CPU Town - Centramon")
clock = pygame.time.Clock()

ASSETS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "Assets"))
GUI_DIR = os.path.join(ASSETS_DIR, "GUI")
IMG_DIR = os.path.join(ASSETS_DIR, "img")
FONT_DIR = os.path.join(ASSETS_DIR, "font")

# --- BATTLE ASSETS ---
def create_gradient_bg(width, height):
    bg = pygame.Surface((width, height))
    top_color = (140, 155, 145)   # Lighter grey-green
    bot_color = (40, 55, 45)      # Darker grey-green for depth
    for y in range(height):
        ratio = y / height
        r = int(top_color[0] * (1 - ratio) + bot_color[0] * ratio)
        g = int(top_color[1] * (1 - ratio) + bot_color[1] * ratio)
        b = int(top_color[2] * (1 - ratio) + bot_color[2] * ratio)
        pygame.draw.line(bg, (r, g, b), (0, y), (width, y))
    return bg

BATTLE_BG_FOREST = create_gradient_bg(settings.WINDOW_WIDTH, settings.WINDOW_HEIGHT)

try:
    player_back_raw = pygame.image.load(os.path.join(IMG_DIR, 'Player1', 'Idle', '0.png')).convert_alpha()
    PLAYER_BATTLE_IMG = pygame.transform.scale(player_back_raw, (int(player_back_raw.get_width() * 3.5), int(player_back_raw.get_height() * 3.5)))
except:
    PLAYER_BATTLE_IMG = pygame.Surface((100, 150), pygame.SRCALPHA)
    PLAYER_BATTLE_IMG.fill((0, 0, 255))
def draw_shutter(screen, progress):
    width, height = screen.get_size()
    bar_height = height // 10
    for i in range(10):
        bar_w = width * progress
        if i % 2 == 0:
            pygame.draw.rect(screen, (0, 0, 0), (0, i * bar_height, bar_w, bar_height))
        else:
            pygame.draw.rect(screen, (0, 0, 0), (width - bar_w, i * bar_height, bar_w, bar_height))

def draw_flash(screen, alpha):
    flash_surf = pygame.Surface(screen.get_size())
    flash_surf.fill((255, 255, 255))
    flash_surf.set_alpha(alpha)
    screen.blit(flash_surf, (0, 0))

def reset_game_state():
    global player_name, player_course, intro_phase, fade_alpha
    player_name = "Alex"; player_course = ""; intro_phase = 0; fade_alpha = 255
    player.rect.x, player.rect.y = 105, 350 # Safe Spawn
    player.hitbox.x, player.hitbox.y = 105, 350
    
    # THE FIX: Give the Map Player its stats back!
    player.battle_hp = 100
    player.max_hp = 100
    player.level = 1
    player.exp = 0
    player.max_exp = 100
    player.potions = 3
    
    # Reset Battle System
    battle_sys.centralian.hp = 100
    battle_sys.centralian.max_hp = 100
    battle_sys.centralian.level = 1
    battle_sys.centralian.exp = 0
    battle_sys.centralian.max_exp = 100
    battle_sys.centralian.potions = 3
    battle_sys.captured_enemies = [] # Empties your roster on retry!
    
    for boss in map_bosses: boss['active'] = True

def load_game_file():
    if os.path.exists("savefile.json"):
        with open("savefile.json", "r") as f:
            return json.load(f)
    return None

def save_game(player_obj, p_name, p_course, bosses):
    save_data = {
        'x': player_obj.rect.x,
        'y': player_obj.rect.y,
        'name': p_name,
        'course': p_course,
        # THE FIX: Safely retrieve the stats, default to starting values if not found
        'hp': getattr(battle_sys.centralian, 'hp', 100),
        'level': getattr(battle_sys.centralian, 'level', 1),
        'exp': getattr(battle_sys.centralian, 'exp', 0),
        'potions': getattr(battle_sys.centralian, 'potions', 3),
        'bosses_defeated': [not b['active'] for b in bosses]
    }
    with open("savefile.json", "w") as f:
        json.dump(save_data, f)
    print("Game Saved Successfully!")
def load_game():
    if os.path.exists("savefile.json"):
        with open("savefile.json", "r") as f:
            return json.load(f)
    return None

def draw_text_wrapped(surface, text, font, color, rect):
    words = text.split(' ')
    lines, current_line = [], ""
    for word in words:
        test_line = current_line + word + " "
        if font.size(test_line)[0] < rect.width:
            current_line = test_line
        else:
            lines.append(current_line)
            current_line = word + " "
    lines.append(current_line)
    
    y_offset = rect.y
    for line in lines:
        rendered = font.render(line, True, color)
        surface.blit(rendered, (rect.x, y_offset))
        y_offset += font.get_linesize() + 4

def create_pixel_cloud():
    surf = pygame.Surface((120, 60), pygame.SRCALPHA)
    white = (255, 255, 255, 200) 
    pygame.draw.rect(surf, white, (20, 20, 80, 30)) 
    pygame.draw.rect(surf, white, (40, 10, 50, 20)) 
    pygame.draw.rect(surf, white, (10, 30, 100, 15)) 
    pygame.draw.rect(surf, (220, 220, 220, 180), (30, 45, 60, 5))
    return surf

cloud_img = create_pixel_cloud()

def load_gui(file_name):
    return pygame.image.load(os.path.join(GUI_DIR, file_name)).convert_alpha()

try:
    bg_img = pygame.transform.scale(load_gui('BACKGROUND.png'), (settings.WINDOW_WIDTH, settings.WINDOW_HEIGHT))
except:
    bg_img = pygame.Surface((settings.WINDOW_WIDTH, settings.WINDOW_HEIGHT))
    bg_img.fill((50, 150, 200))

def get_clean_button(file_name, width):
    try:
        raw = load_gui(file_name).convert_alpha()
        raw.set_colorkey((0, 0, 0))
        actual_area = raw.get_bounding_rect()
        cropped = raw.subsurface(actual_area).copy() 
        aspect = cropped.get_height() / cropped.get_width()
        return pygame.transform.smoothscale(cropped, (width, int(width * aspect)))
    except:
        s = pygame.Surface((width, 60))
        s.fill((255, 255, 255))
        return s

start_img = get_clean_button('START_BUTTON.png', 220)
quit_img = get_clean_button('QUIT_BUTTON.png', 220)
app_settings = {
    'music_on': True, 'music_vol': 70, 'music_locked': False,
    'sfx_vol': 50, 'sfx_locked': False
}

MAP_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "samplemap"))
game_world = World(os.path.join(MAP_DIR, "MAP-DONE.tmx"))
player = Player(105, 350)

try:
    foreground_raw = pygame.image.load(os.path.join(MAP_DIR, "FOREGROUND.png")).convert_alpha()
    world_width, world_height = 960 * 3, 960 * 3
    foreground_img = pygame.transform.scale(foreground_raw, (world_width, world_height))
except:
    foreground_img = pygame.Surface((960*3, 960*3), pygame.SRCALPHA)

battle_sys = BattleSystem(screen) 

# --- THE CRASH FIX: Ensure EXP & Level always exist ---
if not hasattr(battle_sys.centralian, 'level'):
    battle_sys.centralian.level = 1
if not hasattr(battle_sys.centralian, 'exp'):
    battle_sys.centralian.exp = 0
if not hasattr(battle_sys.centralian, 'max_exp'):
    battle_sys.centralian.max_exp = 100

# ==========================================
# CHUNK 2: DYNAMIC MAP BOSSES & CUTSCENE DATA
# ==========================================
GAME_STATE = "MENU" 
DEBUG_MODE = True 
has_damaged_device = False
battle_cooldown = 0 
camera_offset_x = 0
camera_offset_y = 0
fade_alpha = 0 
save_msg_timer = 0
transition_timer = 0
transition_speed = 2  
battle_intro_timer = 0 
victory_timer = 0
exp_gained = 0

intro_phase = 0
player_name = "Alex" 
current_npc = None# Default to Joyle so it doesn't crash
player_course = ""
typing_name = False
typing_course = False

try:
    intro_bg_path = os.path.join(IMG_DIR, 'ProfessorGab', 'background.png') 
    intro_bg_raw = pygame.image.load(intro_bg_path).convert()
    zoom_w = int(settings.WINDOW_WIDTH * 1.5)
    zoom_h = int(settings.WINDOW_HEIGHT * 1.5)
    intro_bg = pygame.transform.scale(intro_bg_raw, (zoom_w, zoom_h))

    prof_path = os.path.join(IMG_DIR, 'ProfessorGab', 'prof_gab.png')
    prof_img = pygame.image.load(prof_path).convert_alpha()
    prof_img = pygame.transform.smoothscale(prof_img, (650, 650)) 
except Exception as e:
    print(f"Error loading images: {e}")
    intro_bg = pygame.Surface((settings.WINDOW_WIDTH, settings.WINDOW_HEIGHT))
    intro_bg.fill((30, 40, 50)) 
    prof_img = pygame.Surface((200, 300))
    prof_img.fill((200, 200, 200))

# --- THE FONT FIX ---
try:
    font_path = os.path.join(FONT_DIR, 'TTF', 'dogicapixel.ttf') 
    font_large = pygame.font.Font(font_path, 30) 
    font_medium = pygame.font.Font(font_path, 20)
except Exception:
    try:
        alt_path = os.path.join(FONT_DIR, 'dogicapixel.ttf')
        font_large = pygame.font.Font(alt_path, 30) 
        font_medium = pygame.font.Font(alt_path, 20)
    except Exception as e:
        print(f"Error loading font: {e}")
        font_large = pygame.font.SysFont('Arial', 30, bold=True)
        font_medium = pygame.font.SysFont('Arial', 20, bold=True)

victory_text_y = settings.WINDOW_HEIGHT
victory_lines = [
    "The dust settles.",
    "The final Brainrot, Bombi, has fallen.",
    "The chaotic energy that plagued the lands has cleared.",
    "Peace has finally returned to CPU Town.",
    "Alex stands victorious.",
    "The Centramon journey is complete... for now.",
    "",
    "Thank you for playing!"
]

BOSS_ROSTER = ['Sahur', 'Banani', 'Ballerina', 'Larila', 'BrrBrr', 'Assassino', 'Tralala', 'Bombi']
map_bosses = []
current_battling_boss = None 

for i, trigger in enumerate(game_world.trigger_rects):
    if i >= len(BOSS_ROSTER): break 
    boss_name = BOSS_ROSTER[i]
    
    frames = []
    frame_num = 0
    while True:
        try:
            boss_path = os.path.join(IMG_DIR, boss_name, 'Idle', f'{frame_num}.png')
            img = pygame.image.load(boss_path).convert_alpha()
            img = pygame.transform.scale(img, (int(img.get_width() * 1.5), int(img.get_height() * 1.5)))
            frames.append(img)
            frame_num += 1
        except:
            break 
            
    if not frames: 
        fallback = pygame.Surface((50, 50)); fallback.fill((255, 0, 0))
        frames = [fallback]
        
    map_bosses.append({
        'stage': i + 1,
        'name': boss_name,
        'rect': trigger,
        'frames': frames,
        'current_frame': 0.0,
        'active': True
    })

try:
    front_raw = pygame.image.load(os.path.join(ASSETS_DIR, 'NPC', 'Joyle_front.png')).convert_alpha()
    front_raw.set_colorkey((0, 0, 0)) 
    joyle_front = pygame.transform.smoothscale(front_raw, (45, 65))

    side_raw = pygame.image.load(os.path.join(ASSETS_DIR, 'NPC', 'joyle_side.png')).convert_alpha()
    side_raw.set_colorkey((0, 0, 0))
    joyle_side = pygame.transform.smoothscale(side_raw, (45, 65))
except Exception as e:
    print(f"Failed to load Joyle: {e}")
    joyle_front = pygame.Surface((45, 65)); joyle_front.fill((0, 255, 255))
    joyle_side = joyle_front

npc_x = 150 
npc_y = 300 

npc_data = {
    'name': 'Joyle',
    'rect': pygame.Rect(npc_x, npc_y, 45, 65), 
    'img_front': joyle_front,
    'img_side': joyle_side,
    'dialogue': [
        "Hey! I'm Joyle.", 
        "It's dangerous out here with all the Brainrot.", 
        "Good luck, Centralian!"
    ]
}
# --- NATHANIEL NPC SETUP ---
try:
    # Use Joyle's images for now to save time, or a different PNG if you have one
    nathaniel_img = pygame.transform.smoothscale(pygame.image.load(os.path.join(ASSETS_DIR, 'NPC', 'joyle_side.png')).convert_alpha(), (45, 65))
except:
    nathaniel_img = pygame.Surface((45, 65)); nathaniel_img.fill((255, 200, 0))

npc2_data = {
    'name': 'Nathaniel',
    'rect': pygame.Rect(480, 450, 45, 65), # Place him further in the map
    'img': nathaniel_img,
    'dialogue': [
        "Alex! The Professor is acting strange.",
        "I’ve setup a local patch. Let me scan your Brainrots...",
        "SYSTEM: ALL CPU-MON HEALTH RESTORED.",
        "Good luck... I think something big is coming."
    ]
}

# --- THE HEIRLOOM CITY ARCHIVE ENTRIES (GAB'S BANTER) ---
GAB_PRE_BATTLE = {
    1: ["CURATOR GAB: 'Look at the Sahur, Alex. A relic of the old city gate.'", "CURATOR GAB: 'Its code is brittle. Archive it for the collection.'"],
    2: ["CURATOR GAB: 'The Bananini... a creature of gluttony and shredded data.'", "CURATOR GAB: 'Clean the garden. Do not let it spoil the Essence.'"],
    3: ["CURATOR GAB: 'The Ballerina. A chaotic anomaly in my perfect district.'", "CURATOR GAB: 'She doesn't belong here. Delete her immediately.'"],
    7: ["CURATOR GAB: 'Tralalero's signal is interfering with the City Core.'", "CURATOR GAB: 'Silence the noise, Alex. Precision is everything.'"],
    4: ["CURATOR GAB: 'Nature is trying to reclaim the foundry. How primitive.'", "CURATOR GAB: 'Burn through the vines. The future of Heirloom is steel.'"],
    5: ["CURATOR GAB: 'The Patapim is a high-level Nature threat.'", "CURATOR GAB: 'If you cannot archive this, your own legacy is at risk.'"],
    6: ["CURATOR GAB: 'The Assassin is my personal enforcer.'", "CURATOR GAB: 'Consider this your final examination. Do not fail.'"],
    8: ["CURATOR GAB: 'You found the device... you found the truth.'", "CURATOR GAB: 'Heirloom City was never for the living. It is a tomb.'", "CURATOR GAB: 'And now, the Curator shall close the archives. PERMANENTLY.'"],
    9: ["PROFESSOR GAB: 'So, you've reached my sanctum.'", 
        "PROFESSOR GAB: 'Did you think I was just a simple curator?'", 
        "PROFESSOR GAB: 'I am the one who orchestrated it all!'", 
        "PROFESSOR GAB: 'Heirloom City's data is MINE to control!'", 
        "PROFESSOR GAB: 'Now, witness my True Form and the power of the CORRUPTED CORE!'"]
}
current_dialog_line = 0

clouds = [
    [50, 40, 0.3, 'small'], [600, 70, 0.4, 'small'], 
    [200, 120, 0.6, 'medium'], [450, 150, 0.7, 'medium'],
    [100, 200, 1.2, 'large'], [-300, 80, 1.1, 'large']
]
def draw_clouds():
    for cloud in clouds:
        x, y, speed, size = cloud[0], cloud[1], cloud[2], cloud[3]
        if size == 'large': count, spread, opacity = 35, 120, 160
        elif size == 'medium': count, spread, opacity = 20, 80, 140
        else: count, spread, opacity = 12, 40, 110

        random.seed(int(y)) 
        for _ in range(count):
            rx = x + random.randint(0, spread)
            ry = y + random.randint(10, spread // 3)
            rw = random.randint(20, spread // 2)
            rh = random.randint(5, 12)
            pygame.draw.rect(screen, (150, 180, 210, opacity - 40), (rx, ry, rw, rh))

        for _ in range(count + 5):
            rx = x + random.randint(5, spread - 10)
            ry = y + random.randint(5, spread // 4)
            rw = random.randint(15, spread // 2)
            rh = random.randint(8, 15)
            pygame.draw.rect(screen, (245, 250, 255, opacity), (rx, ry, rw, rh))

        for _ in range(count // 2):
            rx = x + random.randint(10, spread - 20)
            ry = y + random.randint(0, 8)
            rw = random.randint(10, spread // 4)
            rh = random.randint(4, 8)
            pygame.draw.rect(screen, (255, 255, 255, opacity + 40), (rx, ry, rw, rh))

        random.seed() 
        cloud[0] += speed
        if cloud[0] > settings.WINDOW_WIDTH + 200:
            cloud[0] = -250
            cloud[1] = random.randint(30, 250)

click_timer = 0
clicked_btn = None

try:
    img_gab_chill = pygame.image.load('../assets/img/ProfessorGab/prof_chill.png').convert_alpha()
    img_gab_serious = pygame.image.load('../assets/img/ProfessorGab/prof_serious.png').convert_alpha()
    img_gab_angry = pygame.image.load('../assets/img/ProfessorGab/prof_angry.png').convert_alpha()
    
    img_gab_chill = pygame.transform.scale(img_gab_chill, (128, 128))
    img_gab_serious = pygame.transform.scale(img_gab_serious, (128, 128))
    img_gab_angry = pygame.transform.scale(img_gab_angry, (128, 128))
except Exception as e:
    print(f"Portrait Load Error: {e}")
    img_gab_chill = pygame.Surface((128, 128)); img_gab_chill.fill('red')
    img_gab_serious = img_gab_chill; img_gab_angry = img_gab_chill

# ==========================================
# MAIN GAME LOOP
# ==========================================
running = True
while running:
    mouse_clicked = False
    mouse_pos = pygame.mouse.get_pos()

    for event in pygame.event.get():
        if event.type == pygame.QUIT: 
            running = False
        
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1: 
            mouse_clicked = True
        
        if event.type == pygame.KEYDOWN:
            # 1. PAUSE LOGIC
            if event.key == pygame.K_ESCAPE:
                if GAME_STATE == "MAP":
                    GAME_STATE = "PAUSE"
                elif GAME_STATE == "PAUSE":
                    GAME_STATE = "MAP"

            # 2. DEBUG: FORCE GAB TALK (Testing Stage 1)
            if event.key == pygame.K_t:
                current_battling_boss = map_bosses[0]
                GAME_STATE = "DIALOGUE"
                current_npc = {
                    'name': 'Professor Gab',
                    'rect': map_bosses[0]['rect'],
                    'img': img_gab_chill,
                    'dialogue': GAB_PRE_BATTLE[1],
                    'is_boss_intro': True 
                }
                current_dialog_line = 0

            # 3. INTERACTION (E / RETURN)
            if event.key == pygame.K_e or event.key == pygame.K_RETURN:
                if GAME_STATE == "MAP":
                    # CHECK JOYLE
                    if player.hitbox.inflate(150, 150).colliderect(npc_data['rect']):
                        current_npc = npc_data
                        current_dialog_line = 0
                        GAME_STATE = "DIALOGUE"
                    # CHECK NATHANIEL
                    elif player.hitbox.inflate(150, 150).colliderect(npc2_data['rect']):
                        current_npc = npc2_data
                        current_dialog_line = 0
                        GAME_STATE = "DIALOGUE"
                        
                        # HEAL LOGIC: Restore everyone!
                        player.battle_hp = player.max_hp
                        battle_sys.centralian.hp = battle_sys.centralian.max_hp
                        
                        # If the roster was cleared (e.g. after a retry), re-populate it so Nathaniel can heal them
                        if not battle_sys.captured_enemies:
                            # Use the battle system's internal loader logic to bring back the team
                            battle_sys.start_battle(current_battling_boss['stage'] if current_battling_boss else 1)
                        
                        for p in battle_sys.captured_enemies: 
                            p['hp'] = p['max_hp']
                            if p['name'].startswith("CORRUPTED_"):
                                p['name'] = p['name'].replace("CORRUPTED_", "")

                # --- DYNAMIC DIALOGUE SYSTEM ---
                elif GAME_STATE == "DIALOGUE":
                    current_dialog_line += 1
                    
                    # Check if dialogue is finished
                    if current_dialog_line >= len(current_npc['dialogue']):
                        # If this was Professor Gab, start the Transition!
                        if current_npc.get('is_boss_intro'):
                            transition_timer = 0  # Start the black bar wipe
                            GAME_STATE = "TRANSITION" 
                        else:
                            GAME_STATE = "MAP"

            # 4. INTRO NAME/COURSE TYPING
            if typing_name:
                if event.key == pygame.K_RETURN and len(player_name) > 0:
                    typing_name = False
                    intro_phase += 1 
                elif event.key == pygame.K_BACKSPACE:
                    player_name = player_name[:-1]
                else:
                    if len(player_name) < 10 and event.unicode.isprintable():
                        player_name += event.unicode
            
            elif typing_course:
                if event.key == pygame.K_RETURN and len(player_course) > 0:
                    typing_course = False
                    intro_phase += 1 
                elif event.key == pygame.K_BACKSPACE:
                    player_course = player_course[:-1]
                else:
                    if len(player_course) < 4 and event.unicode.isprintable():
                        player_course += event.unicode.upper()
            
            # 5. MISC KEYS (DEBUG & BAG)
            else:
                if event.key == pygame.K_h: 
                    DEBUG_MODE = not DEBUG_MODE
                if event.key == pygame.K_b and GAME_STATE in ["MAP", "BAG"]:
                    GAME_STATE = "BAG" if GAME_STATE == "MAP" else "MAP"
    # ==========================================
    # STATE 0: TITLE SCREEN
    # ==========================================
    if GAME_STATE == "MENU":
        screen.blit(bg_img, (0, 0))
        draw_clouds()
        
        center_x = settings.WINDOW_WIDTH // 2
        start_rect = start_img.get_rect(center=(center_x, 400))
        quit_rect = quit_img.get_rect(center=(center_x, 540))

        if DEBUG_MODE:
            pygame.draw.rect(screen, (255, 0, 0), start_rect, 2)
            pygame.draw.rect(screen, (0, 255, 0), quit_rect, 2)

        if mouse_clicked and click_timer <= 0:
            if start_rect.collidepoint(mouse_pos):
                click_timer, clicked_btn = 12, "START_TRANSITION"
            elif quit_rect.collidepoint(mouse_pos):
                click_timer, clicked_btn = 12, "QUIT"

        for img, rect, btn_id in [(start_img, start_rect, "START_TRANSITION"), (quit_img, quit_rect, "QUIT")]:
            if clicked_btn == btn_id and click_timer > 0:
                s = pygame.transform.smoothscale(img, (int(img.get_width()*0.9), int(img.get_height()*0.9)))
                screen.blit(s, s.get_rect(center=rect.center))
            else:
                screen.blit(img, rect)

        if click_timer > 0:
            click_timer -= 1
            if click_timer <= 0:
                if clicked_btn == "START_TRANSITION": 
                    GAME_STATE = "START_MENU" 
                elif clicked_btn == "QUIT": 
                    running = False
                clicked_btn = None

    # ==========================================
    # STATE 0.2: START MENU (LOAD FIXES)
    # ==========================================
    elif GAME_STATE == "START_MENU":
        screen.blit(bg_img, (0, 0))
        draw_clouds()
        
        center_x = settings.WINDOW_WIDTH // 2
        new_rect = start_img.get_rect(center=(center_x, 380))
        load_rect = start_img.get_rect(center=(center_x, 490))

        if mouse_clicked and click_timer <= 0:
            if new_rect.collidepoint(mouse_pos):
                reset_game_state() 
                click_timer, clicked_btn = 12, "NEW"
                
            elif load_rect.collidepoint(mouse_pos):
                click_timer, clicked_btn = 12, "LOAD"
            
        for txt, rect, btn_id in [("NEW GAME", new_rect, "NEW"), ("LOAD GAME", load_rect, "LOAD")]:
            img = start_img
            if clicked_btn == btn_id and click_timer > 0:
                img = pygame.transform.smoothscale(start_img, (int(start_img.get_width()*0.9), int(start_img.get_height()*0.9)))
            
            curr_rect = img.get_rect(center=rect.center)
            screen.blit(img, curr_rect)

            patch_rect = curr_rect.inflate(-40, -40) 
            pygame.draw.rect(screen, (82, 160, 140), patch_rect, border_radius=5)

            text_surf = font_medium.render(txt, True, (255, 255, 255))
            screen.blit(text_surf, (curr_rect.centerx - text_surf.get_width()//2, curr_rect.centery - text_surf.get_height()//2))

        back_txt = font_medium.render("< BACK TO TITLE", True, (200, 200, 200))
        back_rect = pygame.Rect(center_x - 100, 580, 200, 30)
        screen.blit(back_txt, (center_x - back_txt.get_width()//2, 580))
        
        if mouse_clicked and back_rect.collidepoint(mouse_pos):
            GAME_STATE = "MENU"

        if click_timer > 0:
            click_timer -= 1
            if click_timer <= 0:
                if clicked_btn == "NEW":
                    GAME_STATE, intro_phase, fade_alpha = "INTRO", 0, 255
                elif clicked_btn == "LOAD":
                    d = load_game_file()
                    if d:
                        player.rect.x, player.rect.y = d['x'], d['y']
                        player_name, player_course = d['name'], d['course']
                        
                        # THE FIX: Apply the loaded stats safely back to the centralian
                        battle_sys.centralian.hp = d.get('hp', battle_sys.centralian.max_hp)
                        battle_sys.centralian.level = d.get('level', 1)
                        battle_sys.centralian.exp = d.get('exp', 0)
                        battle_sys.centralian.potions = d.get('potions', 3)
                        
                        for i, state in enumerate(d['bosses_defeated']):
                            if i < len(map_bosses): map_bosses[i]['active'] = not state
                        GAME_STATE = "MAP"
                    else:
                        print("NO SAVE FOUND") 
                clicked_btn = None

    # ==========================================
    # STATE 0.5: PROFESSOR INTRO
    # ==========================================
    elif GAME_STATE == "INTRO":
        bg_x = -(intro_bg.get_width() - settings.WINDOW_WIDTH) // 2
        bg_y = -(intro_bg.get_height() - settings.WINDOW_HEIGHT) // 2
        screen.blit(intro_bg, (bg_x, bg_y))
        
        prof_x = (settings.WINDOW_WIDTH // 2) - (prof_img.get_width() // 2)
        prof_y = 10  
        screen.blit(prof_img, (prof_x, prof_y))

        if intro_phase != 2 and intro_phase != 3:
            dialogue_rect = pygame.Rect(50, settings.WINDOW_HEIGHT - 200, settings.WINDOW_WIDTH - 100, 150)
            pygame.draw.rect(screen, (255, 255, 255), dialogue_rect) 
            pygame.draw.rect(screen, (0, 0, 0), dialogue_rect, width=6) 
            pygame.draw.rect(screen, (150, 150, 150), dialogue_rect.inflate(-12, -12), width=3) 
        
        if intro_phase == 0:
            text = font_large.render("Ah! Welcome to CPU Town.", True, (0, 0, 0))
            screen.blit(text, (80, settings.WINDOW_HEIGHT - 170))
            screen.blit(font_medium.render("[ CLICK TO CONTINUE ]", True, (120, 120, 120)), (80, settings.WINDOW_HEIGHT - 100))
            if mouse_clicked: intro_phase += 1
        
        elif intro_phase == 1:
            text1 = font_large.render("I am Professor Gab. I study", True, (0, 0, 0))
            text2 = font_large.render("the Brainrot phenomenon.", True, (0, 0, 0))
            screen.blit(text1, (80, settings.WINDOW_HEIGHT - 170))
            screen.blit(text2, (80, settings.WINDOW_HEIGHT - 130)) 
            if mouse_clicked: intro_phase += 1
       
        elif intro_phase == 2:
            screen.fill((248, 248, 216)) 
            name_rect = pygame.Rect(100, 50, settings.WINDOW_WIDTH - 200, 120)
            pygame.draw.rect(screen, (248, 248, 248), name_rect, border_radius=5)
            pygame.draw.rect(screen, (120, 120, 120), name_rect, width=4, border_radius=5)
            
            screen.blit(font_medium.render("YOUR NAME?", True, (100, 100, 100)), (130, 70))
            display_name = player_name + "_" * (7 - len(player_name)) 
            spaced_name = " ".join(display_name) 
            screen.blit(font_large.render(spaced_name, True, (50, 50, 50)), (250, 110))
            
            kb_rect = pygame.Rect(80, 200, 500, 350)
            pygame.draw.rect(screen, (216, 152, 96), kb_rect, border_radius=5) 
            pygame.draw.rect(screen, (240, 200, 160), kb_rect, width=4, border_radius=5)
            
            letters = "abcdefghijklmnopqrstuvwxyz"
            start_x, start_y = 120, 230
            spacing_x, spacing_y = 70, 60
            for i, char in enumerate(letters):
                row = i // 6  
                col = i % 6
                char_x = start_x + (col * spacing_x)
                char_y = start_y + (row * spacing_y)
                screen.blit(font_large.render(char, True, (255, 255, 255)), (char_x, char_y))
                
            btn_ok = pygame.Rect(620, 450, 200, 100)
            pygame.draw.rect(screen, (248, 248, 152), btn_ok, border_radius=5) 
            pygame.draw.rect(screen, (160, 160, 100), btn_ok, width=4, border_radius=5)
            
            screen.blit(font_medium.render("[ENTER] = OK", True, (80, 80, 80)), (635, 485))
            screen.blit(font_medium.render("TYPE ON", True, (150, 150, 150)), (650, 250))
            screen.blit(font_medium.render("KEYBOARD", True, (150, 150, 150)), (635, 280))
            typing_name = True 
            
        elif intro_phase == 3:
            typing_course = True 
            screen.fill((216, 230, 248)) 
            
            course_rect = pygame.Rect(100, 50, settings.WINDOW_WIDTH - 200, 120)
            pygame.draw.rect(screen, (248, 248, 248), course_rect, border_radius=5)
            pygame.draw.rect(screen, (70, 100, 150), course_rect, width=4, border_radius=5)
            
            screen.blit(font_medium.render("WHAT IS YOUR COURSE?", True, (100, 100, 100)), (130, 70))
            display_course = player_course + "_" * (4 - len(player_course)) 
            spaced_course = "  ".join(display_course) 
            screen.blit(font_large.render(spaced_course, True, (50, 50, 50)), (320, 110))
            
            info_rect = pygame.Rect(80, 200, 640, 350)
            pygame.draw.rect(screen, (70, 100, 150), info_rect, border_radius=5) 
            pygame.draw.rect(screen, (150, 180, 220), info_rect, width=4, border_radius=5)
            
            screen.blit(font_medium.render("EXAMPLES:", True, (255, 255, 255)), (120, 240))
            screen.blit(font_large.render("BSCS - COMPUTER SCIENCE", True, (200, 220, 255)), (120, 290))
            screen.blit(font_large.render("BSN  - NURSING", True, (200, 220, 255)), (120, 340))
            screen.blit(font_large.render("BSCE - CIVIL ENGINEERING", True, (200, 220, 255)), (120, 390))
            
            screen.blit(font_medium.render("[ENTER] = CONFIRM", True, (255, 255, 255)), (280, 480))

        elif intro_phase == 4:
            text1 = font_large.render(f"Ah, {player_name}! A {player_course}", True, (0, 0, 0))
            text2 = font_large.render("student, eh?", True, (0, 0, 0))
            screen.blit(text1, (80, settings.WINDOW_HEIGHT - 170))
            screen.blit(text2, (80, settings.WINDOW_HEIGHT - 130))
            if mouse_clicked: intro_phase += 1
                
        elif intro_phase == 5:
            text1 = font_large.render("It's dangerous to walk campus", True, (0, 0, 0))
            text2 = font_large.render("alone. Take this!", True, (0, 0, 0))
            screen.blit(text1, (80, settings.WINDOW_HEIGHT - 170))
            screen.blit(text2, (80, settings.WINDOW_HEIGHT - 130))
            if mouse_clicked: intro_phase += 1
                
        elif intro_phase == 6:
            text1 = font_large.render("RECEIVED [ Standard-Issue", True, (0, 150, 0)) 
            text2 = font_large.render("Anti-Brainrot Gun ] !", True, (0, 150, 0)) 
            screen.blit(text1, (80, settings.WINDOW_HEIGHT - 170))
            screen.blit(text2, (80, settings.WINDOW_HEIGHT - 130))
            
            if mouse_clicked:
                try:
                    battle_sys.centralian.name = player_name
                except:
                    pass
                GAME_STATE = "MAP"
                fade_alpha = 255

    # ==========================================
    # STATE 1: EXPLORING THE MAP
    # ==========================================
    elif GAME_STATE == "MAP":
        if battle_cooldown > 0: battle_cooldown -= 1
            
        keys = pygame.key.get_pressed()
        current_obstacles = game_world.obstacle_rects.copy()
        current_obstacles.append(npc_data['rect'])
        
        # --- BOSS COLLISION TRIGGER ---
        # --- BOSS COLLISION (GAB INTERRUPT) ---
        if battle_cooldown <= 0 and fade_alpha <= 0:
            for boss in map_bosses:
                if player.hitbox.colliderect(boss['rect']) and boss['active']:
                    if GAME_STATE == "MAP": 
                        current_battling_boss = boss 
                        GAME_STATE = "DIALOGUE"
                        
                        # Set the right face for the Curator
                        if boss['stage'] <= 3: gab_face = img_gab_chill
                        elif boss['stage'] <= 6: gab_face = img_gab_serious
                        else: gab_face = img_gab_angry
                        
                        current_npc = {
                            'name': 'Professor Gab',
                            'rect': boss['rect'],
                            'img': gab_face,
                            'dialogue': GAB_PRE_BATTLE[boss['stage']],
                            'is_boss_intro': True 
                        }
                        current_dialog_line = 0
                        player.vel_x = 0
                        player.vel_y = 0
                        print(f"DEBUG: Heirloom Protocol Initiated for Stage {boss['stage']}")
        
        if fade_alpha > 0: fade_alpha -= 8
        if fade_alpha <= 0:
            player.update(keys, current_obstacles, DEBUG_MODE)

        MAP_LIMIT = 960 * 3 
        camera_offset_x = player.rect.centerx - (settings.WINDOW_WIDTH // 2)
        camera_offset_y = player.rect.centery - (settings.WINDOW_HEIGHT // 2)
        camera_offset_x = max(0, min(camera_offset_x, MAP_LIMIT - settings.WINDOW_WIDTH))
        camera_offset_y = max(0, min(camera_offset_y, MAP_LIMIT - settings.WINDOW_HEIGHT))

        screen.fill(settings.COLORS['dark'])
        game_world.draw(screen, camera_offset_x, camera_offset_y)
        
        # Draw Joyle
        n_x = npc_data['rect'].x - camera_offset_x
        idle_bob = 2 if (pygame.time.get_ticks() // 400) % 2 == 0 else 0
        n_y = npc_data['rect'].y - camera_offset_y + idle_bob
        
        dx = player.rect.centerx - npc_data['rect'].centerx
        dy = player.rect.centery - npc_data['rect'].centery
        if abs(dx) > abs(dy):
            img_to_draw = npc_data['img_side']
            if dx > 0: img_to_draw = pygame.transform.flip(img_to_draw, True, False)
        else:
            img_to_draw = npc_data['img_front']
        screen.blit(img_to_draw, (n_x, n_y))

        # Draw Nathaniel
        # Draw Nathaniel
        n2_x = npc2_data['rect'].x - camera_offset_x
        n2_y = npc2_data['rect'].y - camera_offset_y
        screen.blit(npc2_data['img'], (n2_x, n2_y))
        
        # DRAW NAME TAG
        if player.hitbox.inflate(150, 150).colliderect(npc2_data['rect']):
            tag = font_medium.render("NATHANIEL (MEDIC)", True, (255, 255, 255))
            screen.blit(tag, (n2_x - 40, n2_y - 30))


        for boss in map_bosses:
            if boss['active']:
                boss['current_frame'] += 0.1 
                if boss['current_frame'] >= len(boss['frames']): boss['current_frame'] = 0
                current_img = boss['frames'][int(boss['current_frame'])]
                img_x = boss['rect'].centerx - (current_img.get_width() // 2) - camera_offset_x
                img_y = boss['rect'].bottom - current_img.get_height() - camera_offset_y + 10
                screen.blit(current_img, (img_x, img_y))

        if battle_cooldown % 10 < 5: 
            player.draw(screen, camera_offset_x, camera_offset_y)

        screen.blit(foreground_img, (0 - camera_offset_x, 0 - camera_offset_y))

        if player.hitbox.inflate(150, 150).colliderect(npc_data['rect']):
            bubble_txt = font_medium.render(" ! ", True, (0, 0, 0))
            b_x = n_x + 22 - (bubble_txt.get_width() // 2)
            b_y = n_y - 30
            pygame.draw.rect(screen, (255, 255, 255), (b_x-5, b_y-2, bubble_txt.get_width()+10, 25), border_radius=5)
            screen.blit(bubble_txt, (b_x, b_y))

    # ==========================================
    # STATE 1.5: DIALOGUE MODE
    # ==========================================
    elif GAME_STATE == "DIALOGUE":
        # 1. DRAW MAP & PLAYER
        screen.fill(settings.COLORS['dark'])
        game_world.draw(screen, camera_offset_x, camera_offset_y)
        
        # 2. DRAW THE WORLD NPC (Only if it's a real person on the map like Joyle/Nathaniel)
        if not current_npc.get('is_boss_intro'):
            active_img = current_npc.get('img_front', current_npc.get('img'))
            idle_bob = 2 if (pygame.time.get_ticks() // 400) % 2 == 0 else 0
            draw_x = current_npc['rect'].x - camera_offset_x
            draw_y = current_npc['rect'].y - camera_offset_y + idle_bob
            screen.blit(active_img, (draw_x, draw_y))

        # 3. DRAW BOSSES & PLAYER
        for boss in map_bosses:
            if boss['active']:
                img_x = boss['rect'].centerx - (boss['frames'][0].get_width() // 2) - camera_offset_x
                img_y = boss['rect'].bottom - boss['frames'][0].get_height() - camera_offset_y + 10
                screen.blit(boss['frames'][int(boss['current_frame'])], (img_x, img_y))

        player.draw(screen, camera_offset_x, camera_offset_y)
        screen.blit(foreground_img, (0 - camera_offset_x, 0 - camera_offset_y))

        # 4. DRAW THE TEXT BOX
        d_rect = pygame.Rect(50, settings.WINDOW_HEIGHT - 200, settings.WINDOW_WIDTH - 100, 150)
        pygame.draw.rect(screen, (30, 30, 35), d_rect) # Darker box for Heirloom vibe
        pygame.draw.rect(screen, (200, 200, 200), d_rect, width=4) # Clean silver border

        # --- 4.5 DRAW THE HD PORTRAIT ---
        # Position the portrait on the left side of the box
        port_x = 65
        port_y = settings.WINDOW_HEIGHT - 315 # Sits slightly above the box

        # THE STAGE 8 TREMOR: If it's Gab and it's the finale, he shakes!
        if current_npc['name'] == 'Professor Gab' and current_battling_boss['stage'] == 8:
            port_x += random.randint(-4, 4)
            port_y += random.randint(-4, 4)

        # Draw the HD Portrait (Chill, Serious, or Angry)
        if 'img' in current_npc:
            screen.blit(current_npc['img'], (port_x, port_y))

        # 5. DRAW DYNAMIC TEXT
        try:
            # Shift the Name and Dialogue to the right to make room for the portrait
            name_x = 210 if 'img' in current_npc else 80
            screen.blit(font_medium.render(current_npc['name'], True, (255, 215, 0)), (name_x, settings.WINDOW_HEIGHT - 185))
            
            current_text = current_npc['dialogue'][current_dialog_line]
            text_safe_area = pygame.Rect(name_x, settings.WINDOW_HEIGHT - 145, settings.WINDOW_WIDTH - (name_x + 80), 100)
            draw_text_wrapped(screen, current_text, font_large, (255, 255, 255), text_safe_area)
        except Exception as e:
            print(f"Dialogue Error: {e}")
    # ==========================================
    # STATE 1.7: BATTLE TRANSITION
    # ==========================================
    elif GAME_STATE == "TRANSITION":
        game_world.draw(screen, camera_offset_x, camera_offset_y)
        player.draw(screen, camera_offset_x, camera_offset_y)
        screen.blit(foreground_img, (0 - camera_offset_x, 0 - camera_offset_y))

        transition_timer += transition_speed
        bar_height = settings.WINDOW_HEIGHT // 10
        
        for i in range(10):
            if i % 2 == 0:
                bar_x = -settings.WINDOW_WIDTH + (transition_timer * 8)
            else:
                bar_x = settings.WINDOW_WIDTH - (transition_timer * 8)
            pygame.draw.rect(screen, (0, 0, 0), (bar_x, i * bar_height, settings.WINDOW_WIDTH, bar_height))

            if transition_timer*15 >= settings.WINDOW_WIDTH:
                GAME_STATE = "BATTLE_INTRO"
                battle_intro_timer = 0
            
                battle_sys.start_battle(current_battling_boss['stage'])
            
            # THE BULLETPROOF FIX: Safely grab the stats, default to starting values if missing
                battle_sys.centralian.max_hp = getattr(player, 'max_hp', 100)
                battle_sys.centralian.hp = getattr(player, 'battle_hp', 100)
                battle_sys.centralian.level = getattr(player, 'level', 1)
                battle_sys.centralian.exp = getattr(player, 'exp', 0)
                battle_sys.centralian.max_exp = getattr(player, 'max_exp', 100)
                battle_sys.centralian.potions = getattr(player, 'potions', 3)

    # ==========================================
    # STATE 1.8: GEN 3 STYLE BATTLE INTRO
    # ==========================================
   # ==========================================
    # STATE 1.8: GEN 3 STYLE BATTLE INTRO
    # ==========================================
    elif GAME_STATE == "BATTLE_INTRO":
        # 1. Background (Consider swapping BATTLE_BG_FOREST for a City theme later)
        screen.blit(BATTLE_BG_FOREST, (0, 0))
        battle_intro_timer += 1
        
        # 2. Movement Math
        p_target_x, p_target_y = 150, settings.WINDOW_HEIGHT - 220
        b_target_x, b_target_y = settings.WINDOW_WIDTH - 250, 250
        
        p_x = min(-400 + (battle_intro_timer * 15), p_target_x)
        b_x = max(settings.WINDOW_WIDTH + 400 - (battle_intro_timer * 15), b_target_x)
        
        target_ui_y = settings.WINDOW_HEIGHT - 160
        ui_y = max(settings.WINDOW_HEIGHT + 200 - (battle_intro_timer * 12), target_ui_y)

        # 3. 3D Platforms
        b_plat = pygame.Rect(0, 0, 260, 70)
        b_plat.center = (b_x, b_target_y + 10)
        pygame.draw.ellipse(screen, (20, 20, 30), b_plat.move(0, 8)) # Darker for Heirloom
        pygame.draw.ellipse(screen, (60, 60, 80), b_plat)
        pygame.draw.ellipse(screen, (100, 100, 140), b_plat.inflate(-20, -10))

        p_plat = pygame.Rect(0, 0, 320, 90)
        p_plat.center = (p_x, p_target_y + 10)
        pygame.draw.ellipse(screen, (20, 20, 30), p_plat.move(0, 8))
        pygame.draw.ellipse(screen, (60, 60, 80), p_plat)
        pygame.draw.ellipse(screen, (100, 100, 140), p_plat.inflate(-20, -10))

        # 4. Sprites
        raw_boss = current_battling_boss['frames'][0]
        big_boss = pygame.transform.scale(raw_boss, (int(raw_boss.get_width() * 2.5), int(raw_boss.get_height() * 2.5)))
        
        b_rect = big_boss.get_rect(midbottom=b_plat.center)
        b_rect.y -= 5
        screen.blit(big_boss, b_rect)

        p_rect = PLAYER_BATTLE_IMG.get_rect(midbottom=p_plat.center)
        p_rect.y -= 10
        screen.blit(PLAYER_BATTLE_IMG, p_rect)
        
        # 5. UI (Heirloom City Style)
        blue_box = pygame.Rect(10, ui_y, settings.WINDOW_WIDTH * 0.7, 150)
        white_box = pygame.Rect(settings.WINDOW_WIDTH * 0.7 + 20, ui_y, settings.WINDOW_WIDTH * 0.3 - 30, 150)
        
        pygame.draw.rect(screen, (30, 30, 35), blue_box) # Matches the Gab Dialogue box
        pygame.draw.rect(screen, (255, 215, 0), blue_box, width=4) # Gold Border
        pygame.draw.rect(screen, (200, 200, 200), white_box)
        pygame.draw.rect(screen, (50, 50, 50), white_box, width=4) 
        
        # Text
        screen.blit(font_large.render(f"Anomalous {current_battling_boss['name']} detected!", True, (255, 255, 255)), (30, ui_y + 30))

        # 6. The Flash Transition
        if battle_intro_timer > 60:
            flash_alpha = min(255, (battle_intro_timer - 60) * 25)
            flash_surf = pygame.Surface((settings.WINDOW_WIDTH, settings.WINDOW_HEIGHT))
            flash_surf.fill((255, 255, 255))
            flash_surf.set_alpha(flash_alpha)
            screen.blit(flash_surf, (0,0))

        # 7. Start the Fight
        if battle_intro_timer > 70:
            GAME_STATE = "BATTLE" # Or "BATTLE_MODE" depending on your variable
    # ==========================================
    # STATE 2: THE BATTLE ARENA
    # ==========================================
    elif GAME_STATE == "BATTLE":
        battle_status = battle_sys.update(mouse_pos, mouse_clicked)
        
        if battle_status == "victory": 
            GAME_STATE = "BATTLE_VICTORY"
            victory_timer = 0
            exp_gained = current_battling_boss['stage'] * 25 
            
        elif battle_status == "fled":
            GAME_STATE = "MAP"
            battle_cooldown = 120
            fade_alpha = 255
            
        elif battle_status == "defeat": 
            GAME_STATE = "CUTSCENE_DEFEAT"

    # ==========================================
    # STATE 2.5: BATTLE VICTORY (SHRINK & CAPTURE)
    # ==========================================
    elif GAME_STATE == "BATTLE_VICTORY":
        screen.blit(BATTLE_BG_FOREST, (0,0))
        
        b_target_x, b_target_y = settings.WINDOW_WIDTH - 250, 250
        p_target_x, p_target_y = 150, settings.WINDOW_HEIGHT - 220
        
        # --- PERFECTLY ALIGNED PLATFORMS ---
        b_plat = pygame.Rect(0, 0, 260, 70)
        b_plat.center = (b_target_x, b_target_y + 10)
        pygame.draw.ellipse(screen, (20, 40, 20), b_plat.move(0, 8))
        pygame.draw.ellipse(screen, (80, 140, 80), b_plat)
        pygame.draw.ellipse(screen, (100, 160, 100), b_plat.inflate(-20, -10))
        
        p_plat = pygame.Rect(0, 0, 320, 90)
        p_plat.center = (p_target_x, p_target_y + 10)
        pygame.draw.ellipse(screen, (20, 40, 20), p_plat.move(0, 8))
        pygame.draw.ellipse(screen, (80, 140, 80), p_plat)
        pygame.draw.ellipse(screen, (100, 160, 100), p_plat.inflate(-20, -10))
        
        p_rect = PLAYER_BATTLE_IMG.get_rect(midbottom=p_plat.center)
        p_rect.y -= 10
        screen.blit(PLAYER_BATTLE_IMG, p_rect)

        victory_timer += 1
        
        # --- POKEMON SHRINK & FADE CAPTURE ---
        raw_boss = current_battling_boss['frames'][0]
        base_w = int(raw_boss.get_width() * 2.5)
        base_h = int(raw_boss.get_height() * 2.5)
        
        shrink_ratio = max(0.01, 1.0 - (victory_timer / 100.0))
        new_w = int(base_w * shrink_ratio)
        new_h = int(base_h * shrink_ratio)
        
        alpha = max(0, 255 - (victory_timer * 3))
        
        if new_w > 0 and new_h > 0 and alpha > 0:
            boss_sprite = pygame.transform.scale(raw_boss, (new_w, new_h))
            boss_sprite.set_alpha(alpha)
            
            b_rect = boss_sprite.get_rect(midbottom=b_plat.center)
            b_rect.y -= 5
            screen.blit(boss_sprite, b_rect)

        if victory_timer > 40: 
            ui_y = settings.WINDOW_HEIGHT - 160
            blue_box = pygame.Rect(10, ui_y, settings.WINDOW_WIDTH - 20, 150)
            pygame.draw.rect(screen, (44, 82, 100), blue_box)
            pygame.draw.rect(screen, (220, 150, 80), blue_box, width=4)
            
            line1 = f"{current_battling_boss['name']} fainted and was captured!"
            line2 = f"Alex gained {exp_gained} EXP!"

            if current_battling_boss['stage'] == 3:
                line1 = "Ballerina fainted. A device fell from her chassis..."
                line2 = "FOUND: [DAMAGED CPU-COMM DEVICE]. Nathaniel might know what this is."
                has_damaged_device = True # Alex now has the item

            screen.blit(font_medium.render(line1, True, (255,255,255)), (30, ui_y + 30))
            screen.blit(font_medium.render(line2, True, (100, 255, 100)), (30, ui_y + 80))

        if victory_timer > 200: 
            # --- THE EXP CRASH FIX ---
            if not hasattr(player, 'exp'): player.exp = 0
            if not hasattr(player, 'max_exp'): player.max_exp = 100
            if not hasattr(player, 'level'): player.level = 1
            if not hasattr(player, 'max_hp'): player.max_hp = 100
            if not hasattr(player, 'battle_hp'): player.battle_hp = 100

            player.exp += exp_gained
            if player.exp >= player.max_exp:
                player.level += 1
                player.exp = 0 
                player.max_hp += 20 
                player.battle_hp = player.max_hp
            
            if current_battling_boss['stage'] == 8:
                # --- TRUE FINALE TRANSITION ---
                MAP_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "samplemap"))
                game_world = World(os.path.join(MAP_DIR, "LABORATORY.tmx"))
                player.rect.x, player.rect.y = 480, 480 # Center of Laboratory
                player.hitbox.x, player.hitbox.y = 480, 480
                
                # Create the final boss trigger for Stage 9
                final_boss_trigger = pygame.Rect(480, 400, 100, 100)
                map_bosses = [{
                    'stage': 9,
                    'name': 'PROF_GAB_CORE',
                    'rect': final_boss_trigger,
                    'frames': current_battling_boss['frames'], # Reuse Bombi/Boss frames for now
                    'current_frame': 0.0,
                    'active': True
                }]
                
                GAME_STATE = "MAP"
                battle_cooldown = 120
                fade_alpha = 255
            elif current_battling_boss['stage'] == 9:
                # --- THE FINAL ENDING ---
                GAME_STATE = "CUTSCENE_VICTORY"
                victory_timer = 0
                victory_text_y = settings.WINDOW_HEIGHT
                
                victory_lines = [
                    "Professor Gab's corrupted army has been dismantled.",
                    "PROFESSOR GAB: 'This isn't over! Heirloom is MINE!'",
                    "With a desperate howl, the Professor retreats into the shadows,",
                    "fleeing far beyond the borders of the city he once ruled.",
                    "",
                    "Wait... the air is changing.",
                    "The digital rot is fading away...",
                    "",
                    "--- 5 YEARS LATER ---",
                    "",
                    "Heirloom City has flourished once again.",
                    "The streets are bright, the data is pure,",
                    "and the legacy of Alex the Centralian is etched in gold.",
                    "Peace has truly returned to CPU Town.",
                    "",
                    "THE END.",
                    "Thank you for playing!"
                ]
            else:
                current_battling_boss['active'] = False
                GAME_STATE = "MAP"
                battle_cooldown = 60
                fade_alpha = 255
    # ==========================================
    # STATE 3: INVENTORY BAG
    # ==========================================
    elif GAME_STATE == "BAG":
        screen.fill(settings.COLORS['dark'])
        game_world.draw(screen, camera_offset_x, camera_offset_y)
        player.draw(screen, camera_offset_x, camera_offset_y)
        screen.blit(foreground_img, (-camera_offset_x, -camera_offset_y))

        overlay = pygame.Surface((settings.WINDOW_WIDTH, settings.WINDOW_HEIGHT))
        overlay.set_alpha(220) 
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))

        title_font = pygame.font.SysFont('Fredoka', 50)
        screen.blit(title_font.render("=== BACKPACK ===", True, (255, 255, 255)), (50, 50))
        
        # Display Stats overlay
        stats_txt = font_medium.render(f"HP: {battle_sys.centralian.hp}/{battle_sys.centralian.max_hp}  |  LVL: {battle_sys.centralian.level}  |  EXP: {battle_sys.centralian.exp}/{battle_sys.centralian.max_exp}", True, (255,255,255))
        screen.blit(stats_txt, (50, 150))

    # ==========================================
    # STATE 4: DEFEAT
    # ==========================================
    elif GAME_STATE == "CUTSCENE_DEFEAT":
        screen.fill((150, 0, 0)) 
        
        death_font = pygame.font.SysFont('Fredoka', 100, bold=True)
        sub_font = pygame.font.SysFont('Fredoka', 40)
        
        screen.blit(death_font.render("YOU DIED", True, (0, 0, 0)), (settings.WINDOW_WIDTH // 2 - 200, settings.WINDOW_HEIGHT // 2 - 100))
        
        retry_text = sub_font.render("[ PRESS 'R' TO TRY AGAIN ]", True, (255, 255, 255))
        menu_text = sub_font.render("[ PRESS 'ESC' FOR TITLE SCREEN ]", True, (255, 200, 200))
        
        screen.blit(retry_text, (settings.WINDOW_WIDTH // 2 - 220, settings.WINDOW_HEIGHT // 2 + 50))
        screen.blit(menu_text, (settings.WINDOW_WIDTH // 2 - 260, settings.WINDOW_HEIGHT // 2 + 100))
        
        keys = pygame.key.get_pressed()
        
        if keys[pygame.K_r]:
            reset_game_state()
            GAME_STATE = "MAP"
            fade_alpha = 255 
            
        elif keys[pygame.K_ESCAPE]:
            reset_game_state()
            GAME_STATE = "MENU"

    # ==========================================
    # STATE 5: VICTORY CUTSCENE (FINAL ENDING)
    # ==========================================
    elif GAME_STATE == "CUTSCENE_VICTORY":
        screen.fill((0, 0, 0)) 
        
        prompter_font = pygame.font.SysFont('Fredoka', 50)
        
        for i, line in enumerate(victory_lines):
            text_surf = prompter_font.render(line, True, (255, 255, 255))
            text_rect = text_surf.get_rect(center=(settings.WINDOW_WIDTH // 2, victory_text_y + (i * 70)))
            screen.blit(text_surf, text_rect)
        
        victory_text_y -= 1 
        
        exit_font = pygame.font.SysFont('Fredoka', 25)
        exit_text = exit_font.render("[ PRESS 'ESC' TO RETURN TO MENU ]", True, (100, 100, 100))
        screen.blit(exit_text, (settings.WINDOW_WIDTH // 2 - 180, settings.WINDOW_HEIGHT - 50))
        
        if pygame.key.get_pressed()[pygame.K_ESCAPE]:
            reset_game_state()
            GAME_STATE = "MENU"

    # ==========================================
    # STATE 6: PAUSE & SETTINGS MENU
    # ==========================================
    elif GAME_STATE == "PAUSE":
        game_world.draw(screen, camera_offset_x, camera_offset_y)
        player.draw(screen, camera_offset_x, camera_offset_y)
        screen.blit(foreground_img, (-camera_offset_x, -camera_offset_y))
        
        overlay = pygame.Surface((settings.WINDOW_WIDTH, settings.WINDOW_HEIGHT))
        overlay.set_alpha(180) 
        overlay.fill((20, 20, 30)) 
        screen.blit(overlay, (0, 0))

        pause_title = font_large.render("--- PAUSED ---", True, (255, 255, 255))
        screen.blit(pause_title, (settings.WINDOW_WIDTH // 2 - pause_title.get_width() // 2, 100))

        center_x = settings.WINDOW_WIDTH // 2
        resume_rect = pygame.Rect(center_x - 150, 200, 300, 50)
        save_rect   = pygame.Rect(center_x - 150, 270, 300, 50)
        load_rect   = pygame.Rect(center_x - 150, 340, 300, 50)
        quit_rect   = pygame.Rect(center_x - 150, 410, 300, 50)

        for r, txt, color in [(resume_rect, "RESUME", (100, 200, 100)), 
                              (save_rect, "SAVE GAME", (100, 150, 200)), 
                              (load_rect, "LOAD GAME", (150, 100, 200)), 
                              (quit_rect, "EXIT TO TITLE", (200, 100, 100))]:
            
            is_hover = r.collidepoint(mouse_pos)
            draw_color = (min(color[0]+30, 255), min(color[1]+30, 255), min(color[2]+30, 255)) if is_hover else color
            
            pygame.draw.rect(screen, draw_color, r, border_radius=8)
            pygame.draw.rect(screen, (255, 255, 255), r, width=3, border_radius=8)
            
            t_surf = font_medium.render(txt, True, (255, 255, 255))
            screen.blit(t_surf, (r.centerx - t_surf.get_width()//2, r.centery - t_surf.get_height()//2))

            if mouse_clicked and is_hover:
                if txt == "RESUME": 
                    GAME_STATE = "MAP"
                elif txt == "SAVE GAME":
                    save_game(player, player_name, player_course, map_bosses)
                    save_msg_timer = 90 
                    GAME_STATE = "MAP"
                elif txt == "LOAD GAME":
                    d = load_game_file()
                    if d:
                        player.rect.x, player.rect.y = d['x'], d['y']
                        player_name, player_course = d['name'], d['course']
                        
                        # THE FIX: Apply the loaded stats back to the centralian
                        battle_sys.centralian.hp = d.get('hp', battle_sys.centralian.max_hp)
                        battle_sys.centralian.level = d.get('level', 1)
                        battle_sys.centralian.exp = d.get('exp', 0)
                        battle_sys.centralian.potions = d.get('potions', 3)
                        
                        for i, state in enumerate(d['bosses_defeated']):
                            if i < len(map_bosses): map_bosses[i]['active'] = not state
                        GAME_STATE = "MAP"
                elif txt == "EXIT TO TITLE":
                    GAME_STATE = "MENU"

    # ==========================================
    # DEBUG OVERLAYS
    # ==========================================
    if DEBUG_MODE and GAME_STATE == "MAP": 
        for obstacle in game_world.obstacle_rects:
            pygame.draw.rect(screen, 'blue', (obstacle.x - camera_offset_x, obstacle.y - camera_offset_y, obstacle.width, obstacle.height), 2)
        pygame.draw.rect(screen, 'red', (player.hitbox.x - camera_offset_x, player.hitbox.y - camera_offset_y, player.hitbox.width, player.hitbox.height), 2)
        for boss in map_bosses:
            if boss['active']:
                pygame.draw.rect(screen, 'green', (boss['rect'].x - camera_offset_x, boss['rect'].y - camera_offset_y, boss['rect'].width, boss['rect'].height), 2)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()