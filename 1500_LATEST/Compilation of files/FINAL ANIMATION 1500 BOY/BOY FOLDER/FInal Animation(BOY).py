import pygame, sys
import traceback

class Character(pygame.sprite.Sprite):
    def __init__(self, pos_x, pos_y):
        super().__init__()
        try:
            # IDLE SPRITES (alex 1–24)
            self.idle_sprites = []
            for i in range(1, 25):
                self.idle_sprites.append(pygame.image.load(f'alex_idle{i}.png'))

            # WALK SPRITES
            self.walk_right = []
            self.walk_back  = []
            self.walk_left  = []
            self.walk_front = []
            
            for i in range(1, 7):
                self.walk_right.append(pygame.image.load(f'Alex_walkR{i}.png'))
                self.walk_back.append(pygame.image.load(f'Alex_walkB{i}.png'))
                self.walk_left.append(pygame.image.load(f'Alex_walkL{i}.png'))
                self.walk_front.append(pygame.image.load(f'Alex_walkF{i}.png'))
            
            # DIRECTIONAL IDLE
            self.idle_right = self.idle_sprites[0:6]
            self.idle_up    = self.idle_sprites[6:12]
            self.idle_left  = self.idle_sprites[12:18]
            self.idle_down  = self.idle_sprites[18:24]
            
            self.state = "idle"
            self.direction = "down"
            self.current_frame = 0
            
            self.image = self.idle_down[0]
            self.image = pygame.transform.scale(
                self.image,
                (self.image.get_width()*2, self.image.get_height()*2)
            )
            self.rect = self.image.get_rect()
            self.rect.topleft = [pos_x, pos_y]
            self.speed = 4
            
        except Exception as e:
            print(f"Sprite error: {e}")
            self.image = pygame.Surface((256, 256))
            self.image.fill((255, 0, 0))
            self.rect = self.image.get_rect()
            self.rect.topleft = [pos_x, pos_y]

    def update(self):
        keys = pygame.key.get_pressed()
        moving = False

        # ❗ NO DIAGONAL MOVEMENT
        if keys[pygame.K_w]:
            self.rect.y -= self.speed
            self.direction = "up"
            moving = True
        elif keys[pygame.K_s]:
            self.rect.y += self.speed
            self.direction = "down"
            moving = True
        elif keys[pygame.K_a]:
            self.rect.x -= self.speed
            self.direction = "left"
            moving = True
        elif keys[pygame.K_d]:
            self.rect.x += self.speed
            self.direction = "right"
            moving = True

        self.state = "walk" if moving else "idle"

        speed = 0.3 if self.state == "walk" else 0.08
        self.current_frame += speed
        if self.current_frame >= 6:
            self.current_frame = 0

        frame = int(self.current_frame)

        try:
            if self.state == "walk":
                if self.direction == "right": sprites = self.walk_right
                elif self.direction == "up": sprites = self.walk_back
                elif self.direction == "left": sprites = self.walk_left
                else: sprites = self.walk_front
            else:
                if self.direction == "right": sprites = self.idle_right
                elif self.direction == "up": sprites = self.idle_up
                elif self.direction == "left": sprites = self.idle_left
                else: sprites = self.idle_down

            original = sprites[frame]
            self.image = pygame.transform.scale(
                original,
                (original.get_width()*2, original.get_height()*2)
            )

        except Exception as e:
            print(f"Frame error: {e}")

        old_center = self.rect.center
        self.rect = self.image.get_rect()
        self.rect.center = old_center


def main():
    pygame.init()
    clock = pygame.time.Clock()
    screen = pygame.display.set_mode((1280, 720))
    pygame.display.set_caption("Alex Animation")

    moving_sprite = pygame.sprite.Group()
    character = Character(200, 200)
    moving_sprite.add(character)

    print("RUNNING! WASD = Walk/Idle directional (NO DIAGONAL)")

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        moving_sprite.update()
        screen.fill((20, 40, 80))
        moving_sprite.draw(screen)
        pygame.display.flip()
        clock.tick(60)


if __name__ == "__main__":
    main()