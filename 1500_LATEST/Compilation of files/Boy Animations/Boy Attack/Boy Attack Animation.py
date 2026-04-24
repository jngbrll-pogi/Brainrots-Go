import pygame, sys

class Animation(pygame.sprite.Sprite):
    def __init__(self, pos_x, pos_y):
        super().__init__()

        # LOAD FRAMES frame_000 → frame_024
        self.frames = []
        for i in range(25):  # changed from 9 → 25
            img = pygame.image.load(f'frame_{i:03}.png')
            img = pygame.transform.scale(
                img,
                (img.get_width()*2, img.get_height()*2)
            )
            self.frames.append(img)

        self.current_frame = 0
        self.image = self.frames[0]
        self.rect = self.image.get_rect(center=(pos_x, pos_y))

    def update(self):
        # ANIMATION SPEED
        self.current_frame += 0.2
        if self.current_frame >= len(self.frames):
            self.current_frame = 0

        frame = int(self.current_frame)

        # UPDATE IMAGE
        old_center = self.rect.center
        self.image = self.frames[frame]
        self.rect = self.image.get_rect()
        self.rect.center = old_center


def main():
    pygame.init()
    clock = pygame.time.Clock()
    screen = pygame.display.set_mode((1280, 720))
    pygame.display.set_caption("Animation Only")

    sprite_group = pygame.sprite.Group()
    animation = Animation(640, 360)
    sprite_group.add(animation)

    print("RUNNING ANIMATION...")

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        sprite_group.update()
        screen.fill((20, 40, 80))
        sprite_group.draw(screen)
        pygame.display.flip()
        clock.tick(60)


if __name__ == "__main__":
    main()