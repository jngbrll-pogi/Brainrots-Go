import pygame
from pygame.locals import *
import sys

settings_bg = None

def run(screen, clock, state):
    global settings_bg
    
    # --- DYNAMIC CENTERING MATH ---
    screen_w = screen.get_width()
    screen_h = screen.get_height()
    cx = screen_w // 2  # The absolute center of your screen

    if settings_bg is None:
        settings_bg_raw = pygame.image.load(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'Assets', 'GUI', 'SETTINGS_BG.webp'))).convert()
        settings_bg = pygame.transform.scale(settings_bg_raw, (screen_w, screen_h))

    settings_font = pygame.font.Font(None, 40)
    settings_small_font = pygame.font.Font(None, 30)

    music_on = state['music_on']
    music_vol = state['music_vol']
    music_locked = state['music_locked']
    sfx_vol = state['sfx_vol']
    sfx_locked = state['sfx_locked']

    running = True
    while running:
        mx, my = pygame.mouse.get_pos()

        # --- FOOLPROOF CENTERED HITBOXES ---
        rect_main_vol = pygame.Rect(0, 0, 240, 60)
        rect_main_vol.center = (cx, 150)
        
        rect_music_lock = pygame.Rect(0, 0, 240, 60)
        rect_music_lock.center = (cx, 450)
        
        rect_sfx_lock = pygame.Rect(0, 0, 240, 60)
        rect_sfx_lock.center = (cx, 550)

        slider_w = 400
        slider_music_rect = pygame.Rect(0, 0, slider_w, 20)
        slider_music_rect.center = (cx, 250)
        
        slider_sfx_rect = pygame.Rect(0, 0, slider_w, 20)
        slider_sfx_rect.center = (cx, 350)
        
        rect_back = pygame.Rect(50, screen_h - 100, 120, 60)

        for e in pygame.event.get():
            if e.type == QUIT:
                pygame.quit(); sys.exit()
            if e.type == KEYDOWN and e.key == K_ESCAPE:
                running = False
            if e.type == MOUSEBUTTONDOWN and e.button == 1:
                if rect_main_vol.collidepoint(mx, my): music_on = not music_on
                if rect_music_lock.collidepoint(mx, my): music_locked = not music_locked
                if rect_sfx_lock.collidepoint(mx, my): sfx_locked = not sfx_locked
                if rect_back.collidepoint(mx, my): running = False 

        # Slider Drag Logic
        if pygame.mouse.get_pressed()[0]: 
            if not music_locked and slider_music_rect.collidepoint(mx, my):
                music_vol = max(0, min(100, int((mx - slider_music_rect.x) * 100 / slider_w)))
            if not sfx_locked and slider_sfx_rect.collidepoint(mx, my):
                sfx_vol = max(0, min(100, int((mx - slider_sfx_rect.x) * 100 / slider_w)))

        # DRAW BACKGROUND
        screen.blit(settings_bg, (0, 0))
        overlay = pygame.Surface((screen_w, screen_h))
        overlay.set_alpha(150); overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))

        # TITLE
        title_surf = settings_font.render("SETTINGS", True, (255, 255, 255))
        screen.blit(title_surf, title_surf.get_rect(center=(cx, 60)))

        # MAIN VOL
        pygame.draw.rect(screen, (0, 0, 0), rect_main_vol)
        pygame.draw.rect(screen, (0, 255, 0) if music_on else (100, 100, 100), rect_main_vol, 4)
        vol_text = settings_font.render("MAIN VOL: ON" if music_on else "MAIN VOL: OFF", True, (0, 255, 0) if music_on else (150, 150, 150))
        screen.blit(vol_text, vol_text.get_rect(center=rect_main_vol.center))

        # MUSIC SLIDER
        m_label = settings_font.render(f"Music Vol: {music_vol}%", True, (255, 255, 255))
        screen.blit(m_label, m_label.get_rect(center=(cx, 220)))
        pygame.draw.rect(screen, (100, 100, 100), slider_music_rect)
        pygame.draw.rect(screen, (0, 255, 0), (slider_music_rect.x, slider_music_rect.y, int(slider_w * music_vol / 100), 20))

        # SFX SLIDER
        s_label = settings_font.render(f"SFX Vol: {sfx_vol}%", True, (255, 255, 255))
        screen.blit(s_label, s_label.get_rect(center=(cx, 320)))
        pygame.draw.rect(screen, (100, 100, 100), slider_sfx_rect)
        pygame.draw.rect(screen, (0, 150, 255), (slider_sfx_rect.x, slider_sfx_rect.y, int(slider_w * sfx_vol / 100), 20))

        # LOCK MUSIC
        pygame.draw.rect(screen, (0, 0, 0), rect_music_lock)
        pygame.draw.rect(screen, (255, 0, 0) if music_locked else (255, 255, 0), rect_music_lock, 4)
        m_lock_text = settings_font.render("UNLOCK MUSIC" if music_locked else "LOCK MUSIC", True, (255, 255, 255))
        screen.blit(m_lock_text, m_lock_text.get_rect(center=rect_music_lock.center))

        # LOCK SFX
        pygame.draw.rect(screen, (0, 0, 0), rect_sfx_lock)
        pygame.draw.rect(screen, (255, 0, 0) if sfx_locked else (255, 255, 0), rect_sfx_lock, 4)
        s_lock_text = settings_font.render("UNLOCK SFX" if sfx_locked else "LOCK SFX", True, (255, 255, 255))
        screen.blit(s_lock_text, s_lock_text.get_rect(center=rect_sfx_lock.center))

        # BACK
        pygame.draw.rect(screen, (50, 50, 50), rect_back)
        pygame.draw.rect(screen, (255, 255, 255), rect_back, 3)
        back_text = settings_font.render("BACK", True, (255, 255, 255))
        screen.blit(back_text, back_text.get_rect(center=rect_back.center))

        pygame.display.flip()
        clock.tick(60)

    return {'music_on': music_on, 'music_vol': music_vol, 'music_locked': music_locked, 'sfx_vol': sfx_vol, 'sfx_locked': sfx_locked}