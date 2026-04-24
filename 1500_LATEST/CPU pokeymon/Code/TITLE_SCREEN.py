from pygame.locals import *
import pygame
import sys
import os
import settings_ui  # IMPORTS your new settings file

# Initialize Pygame
pygame.init()
mainClock = pygame.time.Clock()
pygame.display.set_caption('CPU Town - Title Screen Test')

# Screen Resolution
screen = pygame.display.set_mode((1280, 720), 0, 32)
font = pygame.font.SysFont(None, 20)

# --- GUI PATHS ---
GUI_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "Assets", "GUI"))

def load_gui(file_name):
    return pygame.image.load(os.path.join(GUI_DIR, file_name)).convert_alpha()

# ---------------- SETTINGS STATE (Dictionary) ----------------
# We store these here so they stay saved when you leave the settings menu
app_settings = {
    'music_on': True,
    'music_vol': 70,
    'music_locked': False,
    'sfx_vol': 50,
    'sfx_locked': False
}

# ---------------- IMAGES ----------------
# Main Menu Background - UPDATED PATH
bg_img = load_gui('BACKGROUND.png')
bg_img = pygame.transform.scale(bg_img, (1280, 720))

# Button Images - UPDATED PATHS
start_img = load_gui('START_BUTTON.png')
settings_img = load_gui('SETTING_BUTTON.png')
quit_img = load_gui('QUIT_BUTTON.png')

# SCALED UP BUTTONS: 300 width, 75 height
start_img = pygame.transform.scale(start_img, (300, 75))
settings_img = pygame.transform.scale(settings_img, (300, 75))
quit_img = pygame.transform.scale(quit_img, (300, 75))
# ----------------------------------------


def draw_text(text, font, color, surface, x, y):
    textobj = font.render(text, 1, color)
    textrect = textobj.get_rect()
    textrect.topleft = (x, y)
    surface.blit(textobj, textrect)


def main_menu():
    global app_settings  # Grab our saved settings dictionary

    while True:
        screen.blit(bg_img, (0, 0))
        draw_text('main menu', font, (255, 255, 255), screen, 20, 20)

        mx, my = pygame.mouse.get_pos()

        # Define Button Hitboxes
        button_1 = pygame.Rect(490, 350, 300, 75)  # Start
        button_2 = pygame.Rect(490, 450, 300, 75)  # Settings
        button_3 = pygame.Rect(490, 550, 300, 75)  # Quit

        click = False

        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                sys.exit()
            if event.type == KEYDOWN:
                if event.key == K_ESCAPE:
                    pygame.quit()
                    sys.exit()
            if event.type == MOUSEBUTTONDOWN:
                if event.button == 1:
                    click = True

        # Check for Collisions and Clicks
        if button_1.collidepoint((mx, my)):
            if click:
                game()
        if button_2.collidepoint((mx, my)):
            if click:
                # RUN THE IMPORTED SETTINGS FILE and update our saved settings
                app_settings = settings_ui.run(
                    screen, mainClock, app_settings)
        if button_3.collidepoint((mx, my)):
            if click:
                pygame.quit()
                sys.exit()

        # Draw the Images
        screen.blit(start_img, (button_1.x, button_1.y))
        screen.blit(settings_img, (button_2.x, button_2.y))
        screen.blit(quit_img, (button_3.x, button_3.y))

        pygame.display.update()
        mainClock.tick(60)


def game():
    running = True
    while running:
        screen.fill((0, 0, 0))

        draw_text('game loop running... press ESC to exit to main menu',
                  font, (255, 255, 255), screen, 20, 20)
        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                sys.exit()
            if event.type == KEYDOWN:
                if event.key == K_ESCAPE:
                    running = False

        pygame.display.update()
        mainClock.tick(60)


# Run the game
if __name__ == "__main__":
    main_menu()