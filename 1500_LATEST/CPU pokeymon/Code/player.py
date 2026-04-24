import pygame

class Player(pygame.sprite.Sprite):
    def __init__(self, pos_x, pos_y):
        super().__init__()
        try:
            self.idle_sprites = []
            for i in range(1, 25):
                self.idle_sprites.append(pygame.image.load(f'../assets/player_sprites/Alex_idle{i}.png').convert_alpha())

            self.walk_right, self.walk_back, self.walk_left, self.walk_front = [], [], [], []
            for i in range(1, 7):
                self.walk_right.append(pygame.image.load(f'../assets/player_sprites/Alex_walkR{i}.png').convert_alpha())
                self.walk_back.append(pygame.image.load(f'../assets/player_sprites/Alex_walkB{i}.png').convert_alpha())
                self.walk_left.append(pygame.image.load(f'../assets/player_sprites/Alex_walkL{i}.png').convert_alpha())
                self.walk_front.append(pygame.image.load(f'../assets/player_sprites/Alex_walkF{i}.png').convert_alpha())
            
            self.idle_right = self.idle_sprites[0:6]
            self.idle_up    = self.idle_sprites[6:12]
            self.idle_left  = self.idle_sprites[12:18]
            self.idle_down  = self.idle_sprites[18:24]
            
        except Exception as e:
            print(f"CRITICAL WARNING - Sprite error: {e}")
            self.idle_down = [pygame.Surface((32, 32))]
            self.idle_down[0].fill('red')

        self.state = "idle"
        self.direction = "down"
        self.current_frame = 0
        
        # --- SIZE ADJUSTMENT ---
        # If he looks too big, change this 3 to a 2.5 or 2!
        self.scale = 2.5 
        
        original = self.idle_down[0]
        self.image = pygame.transform.scale(original, (int(original.get_width() * self.scale), int(original.get_height() * self.scale)))
        
        # 1. THE VISUAL RECT (For drawing)
        self.rect = self.image.get_rect()
        self.rect.topleft = [pos_x, pos_y]
        
        # 2. THE HITBOX (For math) - Shrunk to just the feet!
        # inflate(-10, -self.rect.height * 0.5) means: Make it a bit narrower, and cut the height in half.
        self.hitbox = self.rect.inflate(-15, -self.rect.height * 0.5) 
        self.hitbox.midbottom = self.rect.midbottom # Snap the bottom of the hitbox to the bottom of the player
        
        self.speed = 4

        # --- BATTLE STATS (The missing attributes) ---
        self.max_hp = 100
        self.battle_hp = 100
        self.level = 1
        self.exp = 0
        self.max_exp = 100
        self.potions = 3
        
    def update(self, keys, obstacles, debug_mode=False): # Added debug_mode here
        moving = False
        dx = 0
        dy = 0

        # --- TACTICAL SPEED BOOST ---
        # If in debug mode, Alex moves at 3x speed (12) to fly across the map
        current_speed = self.speed * 3 if debug_mode else self.speed

        if keys[pygame.K_w] or keys[pygame.K_UP]:
            dy = -current_speed
            self.direction = "up"
            moving = True
        elif keys[pygame.K_s] or keys[pygame.K_DOWN]:
            dy = current_speed
            self.direction = "down"
            moving = True
        elif keys[pygame.K_a] or keys[pygame.K_LEFT]:
            dx = -current_speed
            self.direction = "left"
            moving = True
        elif keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            dx = current_speed
            self.direction = "right"
            moving = True

        self.state = "walk" if moving else "idle"

        # --- HORIZONTAL MOVEMENT ---
        self.hitbox.x += dx
        
        # NOCLIP CHECK: Only check collisions if NOT in debug mode
        if not debug_mode:
            for obstacle in obstacles:
                if self.hitbox.colliderect(obstacle):
                    if dx > 0: self.hitbox.right = obstacle.left
                    if dx < 0: self.hitbox.left = obstacle.right

        # --- VERTICAL MOVEMENT ---
        self.hitbox.y += dy
        
        # NOCLIP CHECK: Only check collisions if NOT in debug mode
        if not debug_mode:
            for obstacle in obstacles:
                if self.hitbox.colliderect(obstacle):
                    if dy > 0: self.hitbox.bottom = obstacle.top
                    if dy < 0: self.hitbox.top = obstacle.bottom
                
        # Snap the visual image back to exactly where the math hitbox ended up!
        self.rect.midbottom = self.hitbox.midbottom

        # ... (Rest of your Animation Math remains exactly the same) ...

    def draw(self, screen, offset_x, offset_y):
        screen.blit(self.image, (self.rect.x - offset_x, self.rect.y - offset_y))