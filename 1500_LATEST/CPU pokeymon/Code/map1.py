import pygame, sys
from pytmx.util_pygame import load_pygame

pygame.init()
screen = pygame.display.set_mode((512, 512))

# 1. Load the map using your specific path
tmx_data = load_pygame(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "samplemap", "MAP-DONE.tmx")))

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
    screen.fill((0, 0, 0))
    for layer in tmx_data.visible_layers:
        if hasattr(layer, 'data'):
            for x, y, gid in layer:
                tile = tmx_data.get_tile_image_by_gid(gid)
                if tile:
                    screen.blit(tile, (x * 16, y * 16))

    pygame.display.flip()