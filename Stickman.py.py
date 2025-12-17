import pygame
from pygame.locals import *
pygame.init()

clock=pygame.time.Clock()
fps=60

window_height=(900)
window_width=(1600)

screen=pygame.display.set_mode((0,0),pygame.FULLSCREEN)
window_width=screen.get_width()
window_height=screen.get_height()
pygame.display.set_caption("Stick Man")

# ---------------- Load Images ----------------
background = pygame.image.load("bg1.png")
background = pygame.transform.scale(background,(window_width,window_height))
start_img = pygame.image.load("startbutton.png")
exit_img = pygame.image.load("exitbutton.png")

# ---------------- Fonts ----------------
font = pygame.font.SysFont("Arial", 130, bold=True)
font_score = pygame.font.SysFont("Arial", 30, bold=True)


# ---------------- Colors ----------------
black = (0, 0, 0)
green = (241, 173, 164)

# ---------------- Variables ----------------
block_size = 40
game_over = 0
main_menu = True
score = 0
win_time=None

# ---------------- Player Class ----------------
class Player():
    def __init__(self, x, y):
        self.reset(x, y)

    def update(self, game_over):
        #STOP movement if player has won
        if game_over==1:
            self.vel_y=0
            self.in_air=False
            return 1

        dx = 0
        dy = 0
        walk_cooldown = 15
        thresh = 20

        if game_over == 0:
            key = pygame.key.get_pressed()

            # Jump
            if key[pygame.K_SPACE] and self.jump == False and self.in_air == False:
                self.vel_y = -17
                self.jump = True

            if key[pygame.K_SPACE] == False:
                self.jump = False

            # Move Left
            if key[pygame.K_LEFT]:
                dx -= 5
                self.counter += 2
                self.direction = -1

            # Move Right
            if key[pygame.K_RIGHT]:
                dx += 5
                self.counter += 2
                self.direction = 1

            # Animation
            if self.counter > walk_cooldown:
                self.counter = 0
                self.index += 1
                if self.index >= len(self.image_right):
                    self.index = 0
                self.image = self.image_right[self.index]

            if self.direction == 1:
                self.image = self.image_right[self.index]
            if self.direction == -1:
                self.image = self.image_left[self.index]

            # Gravity
            self.vel_y += 0.9
            if self.vel_y > 10:
                self.vel_y = 10
            dy += self.vel_y
            # collision
            self.in_air = True
            for block in world1.block_list:

                # collision in x direction
                if block[1].colliderect(self.rect.x + dx, self.rect.y, self.width, self.height):
                    dx = 0

                # collision in y direction
                if block[1].colliderect(self.rect.x, self.rect.y + dy, self.width, self.height):

                    # jumping
                    if self.vel_y < 0:
                        dy = block[1].bottom - self.rect.top
                        self.vel_y = 0

                    # falling
                    elif self.vel_y >=0:
                        dy = block[1].top - self.rect.bottom
                        self.vel_y = 0
                        self.in_air = False


# collision with spikes
            if pygame.sprite.spritecollide(self, spike_group, False):
                game_over = -1


# collision with enemy
            if pygame.sprite.spritecollide(self, enemy_group, False):
                game_over = -1



                    


# collision with moving block
            for block in movingblock_group:
   # collision in x direction
                if block.rect.colliderect(self.rect.x + dx, self.rect.y, self.width, self.height):
                    dx = 0

    # collision in y direction
                if block.rect.colliderect(self.rect.x, self.rect.y + dy, self.width, self.height):

        # if below block
                    if abs((self.rect.top + dy) - block.rect.bottom) < thresh:
                        self.vel_y = 0
                        dy = block.rect.bottom - self.rect.top

        # if above block
                    elif abs((self.rect.bottom + dy) - block.rect.top) < thresh:
                        self.rect.bottom = block.rect.top - 1
                        dy = 0
                        self.in_air = False
        # move sideways with platform
                    if block.move_x != 0:
                        self.rect.x += block.move_direction

            # --- GATE TOUCH CHECK (STOP AT EDGE) ---
            for gate in gate_group:
    # touching gate from left side
                if self.rect.right + dx >= gate.rect.left and \
                   self.rect.left < gate.rect.left and \
                   self.rect.bottom > gate.rect.top and \
                   self.rect.top < gate.rect.bottom:
                    self.rect.right = gate.rect.left   # stop at gate
                    self.vel_y = 0
                    return 1
# player coordinates
            self.rect.x += dx
            self.rect.y += dy
            
        screen.blit(self.image, self.rect)
# pygame.draw.rect(screen, (255, 255, 255), self.rect, 1)

        return game_over


    def reset(self, x, y):
        self.image_right = []
        self.image_left = []
        self.index = 0
        self.counter = 0
        for num in range(1, 3):
            player_img = pygame.image.load("player1.png")
            player_img=pygame.transform.scale(player_img,(block_size,block_size*2))
            player_img_left = pygame.transform.flip(player_img, True, False)
            self.image_right.append(player_img)
            self.image_left.append(player_img_left)

        self.image = self.image_right[self.index]
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.width = self.image.get_width()
        self.height = self.image.get_height()
        self.vel_y = 0
        self.jump = False
        self.direction = 0
        self.in_air = True


class Spike(pygame.sprite.Sprite):
    def __init__(self, x, y):
        pygame.sprite.Sprite.__init__(self)
        img = pygame.image.load("spike.png")
        self.image = pygame.transform.scale(img, (block_size, block_size))
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y


class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y):
        pygame.sprite.Sprite.__init__(self)
        img = pygame.image.load("enemy.png")
        self.image = pygame.transform.scale(img, (block_size, block_size))
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.move_direction = 1
        self.move_counter = 0

    def update(self):
        self.rect.x += self.move_direction
        self.move_counter += 1
        if abs(self.move_counter) > 120:
            self.move_direction *= -1
            self.move_counter = 0


class Star(pygame.sprite.Sprite):
    def __init__(self, x, y):
        pygame.sprite.Sprite.__init__(self)
        img = pygame.image.load("star.png" )
        self.image = pygame.transform.scale(img, (block_size - 10, block_size - 10))
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)


def draw_score(text, font, text_col, x, y):
    img = font.render(text, True, text_col)
    screen.blit(img, (x, y))


class Gate(pygame.sprite.Sprite):
    def __init__(self, x, y):
        pygame.sprite.Sprite.__init__(self)
        img = pygame.image.load("gate.png")
        self.image = pygame.transform.scale(img, (block_size * 2, block_size * 3))
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y


class Moving_Block(pygame.sprite.Sprite):
    def __init__(self, x, y, move_x, move_y):
        pygame.sprite.Sprite.__init__(self)
        img = pygame.image.load("moving_block.png")
        self.image = pygame.transform.scale(img, (block_size, block_size // 2))
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.move_direction = 1
        self.move_counter = 0
        self.move_x = move_x
        self.move_y = move_y

    def update(self):
        self.rect.x += self.move_direction * self.move_x
        self.rect.y += self.move_direction * self.move_y
        self.move_counter += 1
        if abs(self.move_counter) > 230:
            self.move_direction *= -1
            self.move_counter = 0
class Button():
    def __init__(self, x, y, image):
        self.image = image
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.clicked = False

    def draw(self):
        action = False
        pos = pygame.mouse.get_pos()
        # mouse clicked condition
        if self.rect.collidepoint(pos):
            if pygame.mouse.get_pressed()[0] == 1 and self.clicked == False:
                action = True
                self.clicked = True

            if pygame.mouse.get_pressed()[0] == 0:
                self.clicked = False

        screen.blit(self.image, self.rect)

        return action


class World():
    def __init__(self, data):
        self.block_list = []

        block_img = pygame.image.load("block.png")
        block1_img = pygame.image.load("block2.png")

        row_count = 0
        for row in data:
            col_count = 0
            for block in row:
                if block == 1:
                    img = pygame.transform.scale(block_img, (block_size, block_size))
                    img_rect = img.get_rect()
                    img_rect.x = col_count * block_size
                    img_rect.y = row_count * block_size
                    block = (img, img_rect)
                    self.block_list.append(block)

                if block == 2:
                    spike = Spike(col_count * block_size,row_count * block_size + 18)
                    spike_group.add(spike)

                if block == 3:
                    enemy = Enemy(col_count * block_size,row_count * block_size)
                    enemy_group.add(enemy)

                if block == 4:
                    star = Star(col_count * block_size + (block_size // 2),row_count * block_size + (block_size // 2))
                    star_group.add(star)

                if block == 5:
                    movingblock = Moving_Block(col_count * block_size,row_count * block_size,1,0)
                    movingblock_group.add(movingblock)

                if block == 6:
                    movingblock = Moving_Block(col_count * block_size,row_count * block_size,0,1)
                    movingblock_group.add(movingblock)

                
                if block==7:
                    img=pygame.transform.scale(block1_img,(block_size,block_size))
                    img_rect=img.get_rect()
                    img_rect.x=col_count*block_size
                    img_rect.y=row_count*block_size
                    block=(img,img_rect)
                    self.block_list.append(block)
                    
                if block == 9:
                    gate = Gate(col_count * block_size,row_count * block_size)
                    gate_group.add(gate)

                col_count += 1
            row_count += 1
    def draw(self):
        for block in self.block_list:
            screen.blit(block[0], block[1])
        # pygame.draw.rect(screen, (255,255,255), block[1], 1)
world_data = [
[7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7],
[7,4,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,9,0,7],
[7,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,7],
[7,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,7],
[7,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,7],
[7,0,4,0,0,0,4,0,0,0,4,0,0,0,0,0,0,0,0,0,0,0,0,0,7,7,0,0,0,0,0,7],
[7,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,7],
[7,3,0,0,0,0,0,0,0,1,1,1,1,0,0,0,5,5,0,0,0,0,0,0,2,2,0,0,0,0,0,7],
[7,1,1,1,1,0,0,6,6,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,0,0,0,0,0,7],
[7,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,4,0,0,0,7],
[7,0,0,0,0,0,0,0,0,4,0,0,0,0,4,0,0,0,7,7,7,0,0,0,0,0,0,0,0,0,0,7],
[7,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,7],
[7,0,0,4,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,4,0,0,0,0,0,0,0,0,7],
[7,0,0,0,0,0,0,0,0,0,0,0,0,0,3,0,0,0,0,0,0,0,0,0,0,0,0,6,6,0,0,7],
[7,0,0,0,0,2,0,0,0,0,0,0,1,1,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0,0,7],
[7,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,2,2,0,0,0,0,0,4,0,7],
[7,0,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,0,0,0,0,0,0,7],
[7,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,7],
[7,0,0,0,0,0,7,7,7,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,7],
[7,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,0,0,0,0,0,0,0,0,0,0,1,1,7],
[7,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,7,7,7,1,1,0,0,0,0,0,0,0,0,0,0,7],
[7,0,0,0,0,0,0,0,0,0,0,0,1,1,7,7,7,7,7,7,7,1,1,0,0,0,0,0,0,0,0,7],
[7,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,7],
[7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7,7],
]
#-----------sprite  groups------
spike_group=pygame.sprite.Group()
enemy_group=pygame.sprite.Group()
star_group=pygame.sprite.Group()
gate_group=pygame.sprite.Group()
movingblock_group=pygame.sprite.Group()
#create player and world
player1=Player(100,100)
world1=World(world_data)

start_button = Button(window_width // 2 - 100,window_height // 2 - 100,start_img)
exit_button = Button(window_width // 2 - 100,window_height // 2 + 50,exit_img)

run = True
while run:
    clock.tick(fps)
    screen.blit(background, (0, 0))

    if main_menu:
        if start_button.draw():
            score = 0
            time_limit=120
            start_time=0
            star_group.empty()
            enemy_group.empty()
            spike_group.empty()
            gate_group.empty()
            movingblock_group.empty()

            world1 = World(world_data)
            player1.reset(100, 100)

            game_over = 0
            start_time=pygame.time.get_ticks()
            main_menu = False  
        if exit_button.draw():
            run = False
    else:
        world1.draw()

        spike_group.draw(screen)
        enemy_group.draw(screen)
        star_group.draw(screen)
        gate_group.draw(screen)
        movingblock_group.draw(screen)

        new_state = player1.update(game_over)
        if new_state != game_over:
            game_over = new_state


        if game_over == -1:
            player1.reset(100,window_height-140)
            game_over = 0
        
        if game_over == 1:
            if win_time is None:
                win_time = pygame.time.get_ticks()
            overlay = pygame.Surface((window_width, window_height))
            overlay.set_alpha(180)
            overlay.fill((0, 0, 0))
            screen.blit(overlay, (0, 0))

            draw_score("!!! WINNER !!!", font, green, window_width // 2 - 350,window_height // 2 - 200)
              #
            # show buttons AFTER WIN
            if start_button.draw():
                # restart game
                score = 0
                win_time=None
                star_group.empty()
                enemy_group.empty()
                spike_group.empty()
                gate_group.empty()
                movingblock_group.empty()
         

                world1 = World(world_data)
                player1.reset(100, 100)
                game_over = 0

            if exit_button.draw():
                run = False
            if pygame.time.get_ticks() - win_time > 2000:
                win_time = None
                main_menu = True
                game_over = 0
                continue


        if game_over == 0:
            elapsed_time = (pygame.time.get_ticks() - start_time) // 1000
            remaining_time = time_limit - elapsed_time

            # TIME UP → BACK TO MAIN MENU
            if remaining_time <= 0:
                main_menu = True
                game_over = 0
                continue   # skip rest of this frame
            enemy_group.update()
            movingblock_group.update()

            if pygame.sprite.spritecollide(player1, star_group, True):
                score += 1
            draw_score("X " + str(score),font_score,black,block_size * 2,block_size + 10)
            draw_score("Time: " + str(remaining_time),font_score,black,window_width - 200,block_size + 10)

    for event in pygame.event.get():
        if event.type == QUIT:
            run = False
        if event.type == KEYDOWN and event.key == K_ESCAPE:
            run = False

    pygame.display.update()
    
pygame.quit()
