import pygame
from pygame.locals import *
import sys

# We will load the background only when the menu is opened for the first time
settings_bg = None


def run(screen, clock, state):
    global settings_bg

    # Load the background image if it hasn't been loaded yet
    if settings_bg is None:
        settings_bg_raw = pygame.image.load(
            'MENU/images/SETTINGS_BG.webp').convert()
        settings_bg = pygame.transform.scale(settings_bg_raw, (1280, 720))

    # Initialize fonts
    settings_font = pygame.font.Font(None, 40)
    settings_small_font = pygame.font.Font(None, 30)

    # Extract the current settings from the 'state' dictionary passed from main.py
    music_on = state['music_on']
    music_vol = state['music_vol']
    music_locked = state['music_locked']
    sfx_vol = state['sfx_vol']
    sfx_locked = state['sfx_locked']

    running = True
    while running:
        mx, my = pygame.mouse.get_pos()

        for e in pygame.event.get():
            if e.type == QUIT:
                pygame.quit()
                sys.exit()
            if e.type == KEYDOWN:
                if e.key == K_ESCAPE:
                    running = False
            if e.type == MOUSEBUTTONDOWN:
                if e.button == 1:  # Left click
                    if 450 <= mx <= 650 and 120 <= my <= 180:
                        music_on = not music_on
                    if 450 <= mx <= 650 and 500 <= my <= 560:
                        music_locked = not music_locked
                    if 450 <= mx <= 650 and 580 <= my <= 640:
                        sfx_locked = not sfx_locked
                    if 80 <= mx <= 180 and 600 <= my <= 660:
                        running = False  # Back button returns to main menu

        # Sliders (only when not locked AND left mouse button is held down)
        mouse_buttons = pygame.mouse.get_pressed()
        if mouse_buttons[0]:  # Left click is held
            if not music_locked and 450 <= mx <= 850 and 220 <= my <= 240:
                music_vol = max(0, min(100, int((mx - 450) * 100 / 400)))
            if not sfx_locked and 450 <= mx <= 850 and 320 <= my <= 340:
                sfx_vol = max(0, min(100, int((mx - 450) * 100 / 400)))

        # Hover detection
        hover_music_toggle = 450 <= mx <= 650 and 120 <= my <= 180
        hover_music_lock = 450 <= mx <= 650 and 500 <= my <= 560
        hover_sfx_lock = 450 <= mx <= 650 and 580 <= my <= 640
        hover_back = 80 <= mx <= 180 and 600 <= my <= 660

        # Draw background
        screen.blit(settings_bg, (0, 0))

        # Dark overlay for readability
        overlay = pygame.Surface((1280, 720))
        overlay.set_alpha(120)
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))

        # Title with glow effect
        shadow_title = settings_font.render("SETTINGS", True, (0, 0, 0))
        screen.blit(shadow_title, (542, 42))
        title_surf = settings_font.render("SETTINGS", True, (255, 255, 255))
        screen.blit(title_surf, (540, 40))

        # Main Volume Toggle
        tog_surf = pygame.Surface((200, 60))
        tog_surf.set_alpha(220 if hover_music_toggle else 180)
        tog_surf.fill((0, 0, 0))
        screen.blit(tog_surf, (450, 120))
        tog_color = (0, 255, 0) if music_on else (100, 100, 100)
        pygame.draw.rect(screen, tog_color, (450, 120, 200, 60), 4)
        main_surf = settings_font.render(
            "MAIN VOL", True, (0, 255, 0) if music_on else (200, 200, 200))
        screen.blit(main_surf, (460, 130))
        status_surf = settings_small_font.render(
            "ON" if music_on else "OFF", True, (0, 255, 0) if music_on else (150, 150, 150))
        screen.blit(status_surf, (490, 155))

        # Music Volume Slider
        mtrack_surf = pygame.Surface((400, 20))
        mtrack_surf.set_alpha(200)
        mtrack_surf.fill((100, 100, 100))
        screen.blit(mtrack_surf, (450, 220))
        mfw = int(400 * music_vol / 100)
        pygame.draw.rect(screen, (0, 255, 0), (450, 220, mfw, 20))
        mvol_surf = settings_font.render(
            f"Music Vol: {music_vol}%", True, (255, 255, 255))
        screen.blit(mvol_surf, (470, 190))

        # Music Lock Toggle
        mlock_surf = pygame.Surface((200, 60))
        mlock_surf.set_alpha(220 if hover_music_lock else 180)
        mlock_surf.fill((0, 0, 0))
        screen.blit(mlock_surf, (450, 500))
        mlock_color = (255, 0, 0) if music_locked else (255, 255, 0)
        pygame.draw.rect(screen, mlock_color, (450, 500, 200, 60), 4)
        mlock_text = settings_font.render(
            "LOCK MUSIC" if not music_locked else "UNLOCK MUSIC", True, (255, 255, 255))
        screen.blit(mlock_text, (455, 510))

        # SFX Volume Slider
        strack_surf = pygame.Surface((400, 20))
        strack_surf.set_alpha(200)
        strack_surf.fill((100, 100, 100))
        screen.blit(strack_surf, (450, 320))
        sfw = int(400 * sfx_vol / 100)
        pygame.draw.rect(screen, (0, 150, 255), (450, 320, sfw, 20))
        svol_surf = settings_font.render(
            f"SFX Vol: {sfx_vol}%", True, (255, 255, 255))
        screen.blit(svol_surf, (470, 290))

        # SFX Lock Toggle
        slock_surf = pygame.Surface((200, 60))
        slock_surf.set_alpha(220 if hover_sfx_lock else 180)
        slock_surf.fill((0, 0, 0))
        screen.blit(slock_surf, (450, 580))
        slock_color = (255, 0, 0) if sfx_locked else (255, 255, 0)
        pygame.draw.rect(screen, slock_color, (450, 580, 200, 60), 4)
        slock_text = settings_font.render(
            "LOCK SFX" if not sfx_locked else "UNLOCK SFX", True, (255, 255, 255))
        screen.blit(slock_text, (460, 590))

        # Back Button
        back_surf = pygame.Surface((100, 60))
        back_surf.set_alpha(240 if hover_back else 200)
        back_surf.fill((50, 50, 50))
        screen.blit(back_surf, (80, 600))
        pygame.draw.rect(screen, (255, 255, 255), (80, 600, 100, 60), 3)
        back_text = settings_font.render("BACK", True, (255, 255, 255))
        screen.blit(back_text, (90, 610))

        # Status Panel
        status_bg = pygame.Surface((240, 180))
        status_bg.set_alpha(220)
        status_bg.fill((0, 0, 0))
        screen.blit(status_bg, (950, 80))

        y = 100
        screen.blit(settings_small_font.render(
            f"Main Vol {'ON' if music_on else 'OFF'}", True, (0, 255, 0) if music_on else (200, 200, 200)), (960, y))
        y += 40
        screen.blit(settings_small_font.render(
            f"Music {music_vol}% {'LOCKED' if music_locked else ''}", True, (255, 255, 255)), (960, y))
        y += 40
        screen.blit(settings_small_font.render(
            f"SFX {sfx_vol}% {'LOCKED' if sfx_locked else ''}", True, (255, 255, 255)), (960, y))

        pygame.display.flip()
        clock.tick(60)

    # Return the updated settings so main.py remembers them
    return {
        'music_on': music_on,
        'music_vol': music_vol,
        'music_locked': music_locked,
        'sfx_vol': sfx_vol,
        'sfx_locked': sfx_locked
    }
