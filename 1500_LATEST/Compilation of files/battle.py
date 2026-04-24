import pygame
import random

pygame.init()

clock = pygame.time.Clock()
fps = 60

#game window
bottom_panel = 150
screen_width = 800
screen_height = 400 + bottom_panel

screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption('Battle')

#define game variaable 
current_player = 1
total_players = 2 
action_cooldown = 0 
action_wait_time = 90
attack = False
clicked = False
game_over = 0


#define fonts 
font = pygame.font.SysFont('Fredoka', 30)

#define colours
red = (255, 0, 0)
green = (0, 255, 0)


#load images
#bg image
background_img = pygame.image.load('img/Background/bg1.png').convert_alpha()
background_img = pygame.transform.scale(background_img, (screen_width, 400))
#panel image
panel_img = pygame.image.load('img/Panel/panel.png').convert_alpha()
panel_img = pygame.transform.scale(panel_img, (screen_width, bottom_panel))
#load vitory and defeat images
victory_img = pygame.image.load('img/Icons/V.png').convert_alpha()
defeat_img = pygame.image.load('img/Icons/D.png').convert_alpha()
#mark image
mark_img = pygame.image.load('img/Icons/mark.png').convert_alpha()



#creat function for drawing text
def draw_text(text, font, text_col, x, y):
    img = font.render(text, True, text_col)
    screen.blit(img, (x, y))


#function for drawing bg
def draw_bg():
    screen.blit(background_img, (0, 0))

# Function for drawing panel
def draw_panel():
    #draw pane rectangle
    screen.blit(panel_img, (0, screen_height - bottom_panel))
    #show player stats
    draw_text(f'{centralian.name} HP: {centralian.hp}', font, red, 100, screen_height - bottom_panel + 10)
    for count, i in enumerate(enemy_list):
        #show name and health
        draw_text(f'{i.name} HP: {i.hp}', font, red, 550, screen_height - bottom_panel + 10) #to over lap text go back to tutoria part 4 6:51



    
    

#player class
class Player():
    def __init__(self, x, y, name ,max_hp, strength, scale):
        self.name = name
        self.max_hp = max_hp
        self.hp = max_hp
        self.strength = strength
        self.defense = 8
        self.alive = True 
        self.animation_list = []
        self.frame_index = 0
        self.action = 0 #0:idle, 1: attack, 2:hurt, 3:dead
        self.update_time = pygame.time.get_ticks()
        #load idle image
        temp_list = []
        for i in range(9):
            img = pygame.image.load(f'img/{self.name}/Idle/{i}.png').convert_alpha()
            img = pygame.transform.scale(img, (img.get_width() * scale, img.get_height() * scale))
            temp_list.append(img)
        self.animation_list.append(temp_list)
        #load attack image
        temp_list = []
        for i in range(9):
            img = pygame.image.load(f'img/{self.name}/Attack/{i}.png').convert_alpha()
            img = pygame.transform.scale(img, (img.get_width() * scale, img.get_height() * scale))
            temp_list.append(img)
        self.animation_list.append(temp_list)
        #load hurt image
        temp_list = []
        for i in range(9):
            img = pygame.image.load(f'img/{self.name}/Hurt/{i}.png').convert_alpha()
            img = pygame.transform.scale(img, (img.get_width() * scale, img.get_height() * scale))
            temp_list.append(img)
        self.animation_list.append(temp_list)
         #load death image
        temp_list = []
        for i in range(9):
            img = pygame.image.load(f'img/{self.name}/Death/{i}.png').convert_alpha()
            img = pygame.transform.scale(img, (img.get_width() * scale, img.get_height() * scale))
            temp_list.append(img)
        self.animation_list.append(temp_list)
        self.image = self.animation_list[self.action][self.frame_index]
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)

        

    def update(self):
        animation_cooldown = 100
        #handle animation
        #update image
        self.image = self.animation_list[self.action][self.frame_index]
        temp_rect = self.rect.midbottom 
        self.rect = self.image.get_rect()
        self.rect.midbottom = temp_rect
        #check if time passed since last update
        if pygame.time.get_ticks() - self.update_time > animation_cooldown:
            self.update_time = pygame.time.get_ticks()
            self.frame_index += 1
        #if the animation run out reset to start
        if self.frame_index >= len(self.animation_list[self.action]):
            if self.action == 3:
                self.frame_index = len(self.animation_list[self.action]) - 1
            else:
                self.idle()

    def idle(self):
        #set variable to idle animaiton
        self.action = 0
        self.frame_index = 0
        self.update_time = pygame.time.get_ticks()


    def attack(self, target):
        #deal damage to enemy
        rand = random.randint(-5, 5)
        damage = self.strength + rand
        target.hp -= damage
        #run enemy hurt animation
        target.hurt()
        #check if target has died
        if target.hp < 1:
            target.hp = 0
            target.alive = False
            target.death()
        damage_text = DamageText(target.rect.centerx, target.rect.y, str(damage), red)
        damage_text_group.add(damage_text)
        #set variables to attack animation
        self.action = 1
        self.frame_index = 0
        self.update_time = pygame.time.get_ticks()

    def hurt(self):
        #set variable to hurt animaiton
        self.action = 2
        self.frame_index = 0
        self.update_time = pygame.time.get_ticks()

    def death(self):
        #set variable to death animaiton
        self.action = 3
        self.frame_index = 0
        self.update_time = pygame.time.get_ticks()   

    def draw(self):
        screen.blit(self.image, self.rect)  

   

class HealthBar():
    def __init__(self, x, y, hp, max_hp):
        self.x = x
        self.y = y
        self.hp = hp
        self.max_hp = max_hp

    def draw(self, hp):
        #update with new health
        self.hp = hp
        #calcullate health ratio
        ratio = self.hp / self.max_hp
        pygame.draw.rect(screen, red, (self.x, self.y, 150, 20))
        pygame.draw.rect(screen, green, (self.x, self.y, 150 * ratio, 20))

class DamageText(pygame.sprite.Sprite):
    def __init__(self, x, y, damage, colour):
        pygame.sprite.Sprite.__init__(self)
        self.image = font.render(damage, True, colour)
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
        self.counter = 0

    def update(self):
        #move damage text up
        self.rect.y -= 1
        #delete the text after few sec
        self.counter += 0.5
        if self.counter > 30:
            self.kill()



damage_text_group = pygame.sprite.Group()




centralian = Player(180, 270, 'Player1', 100, 30, 0.20)
sahur = Player(650, 270, 'Sahur', 100, 20, 2.)

enemy_list = []
enemy_list.append(sahur)

centralian_health_bar = HealthBar(100, screen_height - bottom_panel + 40, centralian.hp, centralian.max_hp)
sahur_health_bar = HealthBar(550, screen_height - bottom_panel + 40, sahur.hp, sahur.max_hp)



run = True
while run:

    clock.tick(fps)


    #draw background
    draw_bg()

    

    #draw players
    centralian.update()
    centralian.draw()
    for enemy in enemy_list:
        enemy.update()
        enemy.draw()

    #drawn the damage text
    damage_text_group.update()
    damage_text_group.draw(screen)



    #control player actions 
    #reset action variables
    attack = False
    target = None
    #make sure mouse is visable
    pygame.mouse.set_visible(True)
    pos = pygame.mouse.get_pos()
    for count, enemy in enumerate(enemy_list):
        if enemy.rect.collidepoint(pos):
            #hide mouse
            pygame.mouse.set_visible(False)
            #show mark in place of mouse cursor
            screen.blit(mark_img, pos)
            if clicked == True and enemy.alive == True:
                attack = True
                target = enemy_list[count]


        if game_over == 0:
    
    

  
            #player action
            if centralian.alive == True:
                if current_player == 1:
                    action_cooldown += 1
                    if action_cooldown >= action_wait_time:
                        #look for player action
                        #attack
                        if attack == True and target != None:
                            centralian.attack(target)
                            current_player += 1
                            action_cooldown = 0
            else:
                game_over = -1
                


            #enemy action 
            for count, enemy in enumerate(enemy_list):
                if current_player == 2 + count:
                    if enemy.alive == True:
                        action_cooldown += 1
                        if action_cooldown >= action_wait_time:
                            #attack
                            enemy.attack(centralian)
                            current_player += 1
                            action_cooldown = 0
                    else:
                        current_player += 1

            #if all players have had a turn then reset
            if current_player > total_players:
                current_player = 1
    #check if all enemy are dead 
    alive_enemy = 0
    for bandit in enemy_list:
        if enemy.alive == True:
            alive_enemy += 1
    if alive_enemy == 0:
        game_over = 1

    #chec if game is over
    if game_over != 0:
        if game_over == 1:
            screen.blit(victory_img, (250, 50))
        if game_over == -1:
            screen.blit(defeat_img, (250, 50))


    #draw panel
    draw_panel()
    centralian_health_bar.draw(centralian.hp)
    sahur_health_bar.draw(sahur.hp)
    
    
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False
        if event.type == pygame.MOUSEBUTTONDOWN:
            clicked = True
        else:
            clicked = False
    
    pygame.display.update()

pygame.quit()