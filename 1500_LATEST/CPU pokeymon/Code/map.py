import pygame
from pytmx.util_pygame import load_pygame

class World:
    def __init__(self, map_path):
        self.tmx_data = load_pygame(map_path)
        self.zoom = 3 
        self.tile_size = 16 * self.zoom 
        
        # --- THE FIX: Both lists are officially created here ---
        self.obstacle_rects = []
        self.trigger_rects = [] 
        
        for layer in self.tmx_data.layers:
            # 1. Read the solid walls
            if layer.name == 'collisions': 
                for obj in layer:
                    rect = pygame.Rect(
                        obj.x * self.zoom, 
                        obj.y * self.zoom, 
                        obj.width * self.zoom, 
                        obj.height * self.zoom
                    )
                    self.obstacle_rects.append(rect)
                    
            # 2. Read the invisible event zones
            elif layer.name == 'triggers':
                for obj in layer:
                    rect = pygame.Rect(
                        obj.x * self.zoom, 
                        obj.y * self.zoom, 
                        obj.width * self.zoom, 
                        obj.height * self.zoom
                    )
                    self.trigger_rects.append(rect)

    def draw(self, screen, offset_x, offset_y): 
        for layer in self.tmx_data.visible_layers:
            if hasattr(layer, 'data'):
                for x, y, gid in layer:
                    tile = self.tmx_data.get_tile_image_by_gid(gid)
                    if tile:
                        tile = pygame.transform.scale(tile, (self.tile_size, self.tile_size))
                        pos_x = (x * self.tile_size) - offset_x
                        pos_y = (y * self.tile_size) - offset_y
                        screen.blit(tile, (pos_x, pos_y))