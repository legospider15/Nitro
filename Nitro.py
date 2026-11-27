import pygame, useful, nitro_images as images

pygame.init()
pygame.mixer.init()
tile_solididy = {1: "t", 2: "s", 3: "f", 4: "f", 5: "f", 6: "f", 7: "b", 8: "t", 9: "c",
10: "c", 11: "c", 12: "c", 13: "t", 14: "t", 15: "t", 16: "t", 17: "d", 23: "t", 18: "d",
19: "d", 20: "d", 21: "t", 22: "t", 24: "t", 25: "t", 26: "s", 27: "t"}
half_height = 44
half_width = 18
player_rect = pygame.Rect(0, 0, half_width * 2, half_height * 2)
pygame.display.set_caption("Nitro")
font = pygame.font.SysFont("Times", 24)
clock = pygame.time.Clock()
all_tiles = pygame.sprite.Group()
all_entitys = pygame.sprite.Group()
all_lazers = pygame.sprite.Group()
screen = pygame.display.set_mode((960, 720), pygame.RESIZABLE | pygame.SCALED)
all_levels = images.all_levels
level = []
playerx = 250
playery = -1324
screen_height = 13
screen_length = 16
level_length = 40
level_height = fire_rate = 30
player_xspeed = player_yspeed = frame = total_batterys = batterys_earned = world = 0
lazer_speed = lazer_damage = 10
spawn = [250, -1324]
costs = [5, 5, 5]
flip = "right"
can_shoot = keep_going = playing = jump = True
moving = False
pygame.mixer.music.load(images.resource_path("assets/nitro background music.mp3"))
pygame.mixer.music.play(-1)
pygame.mixer.music.set_volume(0.5)

def update_level_size():
    global camx_min,camy_min
    level_pixel_length = level_length * 64
    level_pixel_height = level_height * 64
    camx_min = level_pixel_length - 960 - 128
    camy_min = level_pixel_height - 720 - 64

def get_collision_points(x, y, width,height):
    points = [(x + width, y), (x - width, y),
    (x + width, y + height), (x - width, y - height),
    (x - width, y + height), (x + width, y - height)]
    return [tile_solididy[level[tile_index_at(px, py)]] for px, py in points]

def tile_index_at(x, y):
    return (x // 64) + (y // 64) * level_length + level_length

def goto(x, y,image):
    xpos = (camx - x) - image.get_height()
    ypos = (camy - y) - image.get_width()
    screen.blit(image, (xpos + 480, ypos + 360))

def respawn():
    global playerx, playery, player_xspeed, player_yspeed
    playerx, playery = spawn
    player_xspeed = player_yspeed = 0

def collided():
    global lives, spawn, batterys_earned, keep_going, total_batterys
    playerx_fix,playery_fix = (480 - playerx),(294 - playery)
    collide = get_collision_points(playerx_fix, playery_fix, half_width, half_height)
    if "s" in collide:
        return True
    else:
        if "d" in collide:
            lives -= 1
            respawn()
        elif "c" in collide:
            idx = tile_index_at(playerx_fix, playery_fix)
            if 9 <= level[idx] <= 12:
                images.collect.play()
                level[idx] += 4
                spawn = (playerx, playery)
        elif "b" in collide:
            idx = tile_index_at(playerx_fix, playery_fix)
            if level[idx] == 7:
                images.coin.play()
                level[idx] = 8
                batterys_earned += 1
        elif "f" in collide:
            total_batterys += batterys_earned
            keep_going = False
        return False

def can_jump():
    playerx_fix,playery_fix = (480 - playerx),(294 - playery)
    return "s" in [
    tile_solididy[level[tile_index_at(playerx_fix + half_width, playery_fix + 2)]],
    tile_solididy[level[tile_index_at(playerx_fix + half_width, playery_fix + half_height + 2)]],
    tile_solididy[level[tile_index_at(playerx_fix - half_width, playery_fix + half_height + 2)]]]

def any_collided(x, y, height, width):
    x_fix, y_fix = (480 - x), (294 - y)
    collide = get_collision_points(x_fix, y_fix, width, height)
    return "s" in collide

def make_tiles():
    global all_tiles
    all_tiles.empty()
    tile_place = 0
    for tiley in range(0,screen_height * 64, 64):
        for tilex in range(0,screen_length * 64, 64):
            tile_place += 1
            new_tile = tile(tilex, tiley, tile_place)
            all_tiles.add(new_tile)
        tile_place += level_length - screen_length

def move_player():
    global playerx, playery, player_xspeed, can_shoot, player_rect,\
    player_yspeed, moving,flip, jump, all_lazers,lives
    if key[pygame.K_LEFT] or key[pygame.K_a]:
        player_xspeed += 3
        flip = "left"
        moving = True
    elif key[pygame.K_RIGHT] or key[pygame.K_d]:
        player_xspeed -= 3
        flip = "right"
        moving = True
    else:
        moving = False
    player_yspeed += 30 * jump * (key[pygame.K_UP] or key[pygame.K_w])
    if player_yspeed < -60:
        player_yspeed = -60
    player_xspeed *= 0.8
    player_yspeed -= 2
    #collitions
    playerx += int(player_xspeed)
    if collided():
        playerx -= int(player_xspeed)
        player_xspeed = 0
    playery += int(player_yspeed)
    if collided():
        playery -= int(player_yspeed)
        player_yspeed = 0
    jump = can_jump()
    if key[pygame.K_SPACE] and can_shoot:
        images.pew.play()
        new_lazer = lazer(playerx, playery, flip)
        all_lazers.add(new_lazer)
        can_shoot = False
    player_rect.center = (playerx, playery)
    if any([e.rect.colliderect(player_rect) for e in all_entitys]):
        respawn()
        lives -= 1

def load_level(index):
    global level, spawn, level_length, level_height
    level = useful.unrle(all_levels[index])
    spawn = level[-2], level[-1]
    level_length = level[-4]
    level_height = level[-3]
    update_level_size()
    make_tiles()
    all_entitys.empty()
    all_lazers.empty()
    respawn()

def upgrade_gun():
    global lazer_damage, lazer_speed, fire_rate, costs,\
    click, total_batterys, keep_going, playing, selected
    gun_stats_as_words = ["Lazer damage", "Lazer speed", "Fire rate"]
    selected = 1
    all_buttons = pygame.sprite.Group()
    for i in range(3):
        x = 300 + 180 * i
        new_button = button(x, 360, gun_stats_as_words[i], i)
        all_buttons.add(new_button)
    while True:
        screen.fill((255, 255, 255))
        all_buttons.update()
        gun_stats = [lazer_damage, lazer_speed, fire_rate]
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    return
            if event.type == pygame.MOUSEBUTTONDOWN:
                for i in range(3):
                    if selected == i and total_batterys >= round(costs[i]):
                        total_batterys -= round(costs[i])
                        costs[i] *= 1.5
                        if selected == 0:
                            lazer_damage += 2
                        elif selected == 1:
                            lazer_speed += 2
                        elif selected == 2:
                            fire_rate = max(2, fire_rate - 4)
        for i in range(3):
            x = 300 + 180 * i
            cost_text = font.render(f"${round(costs[i])}", True,(0, 0, 0))
            screen.blit(cost_text, cost_text.get_rect(center=(x, 400)))
            stat_text = font.render(f"{gun_stats_as_words[i]}:{gun_stats[i]}", True, (0, 0, 0))
            screen.blit(stat_text, stat_text.get_rect(center=(x, 440)))
        text = font.render(f"Batterys:{total_batterys}   (press ESC to leave)", True, (0, 0, 0))
        screen.blit(text, (32, 32))
        pygame.display.flip()
        clock.tick(30)

class button(pygame.sprite.Sprite):
    def __init__(self,x, y, words, tag):
        super().__init__()
        self.tag = tag
        self.words = words
        self.text = font.render(self.words, True, (0, 0, 0))
        self.image = self.text
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)

    def update(self):
        global selected
        pos = pygame.mouse.get_pos()
        if self.rect.collidepoint(pos):
            selected = self.tag
            self.image = font.render(self.words, True,(0, 255, 0))
        else:
            self.image = font.render(self.words, True,(0, 0, 0))
        screen.blit(self.image, self.rect)

class tile(pygame.sprite.Sprite):
    def __init__(self, tilex_pos, tiley_pos, tile):
        pygame.sprite.Sprite.__init__(self)
        self.image = images.tile_key[1]
        self.rect = self.image.get_rect()
        self.rect.x = self.rect.y = 0
        self.tilex_pos = tilex_pos
        self.tiley_pos = tiley_pos
        self.tile = tile

    def update(self):
        global level
        self.index = self.tile + (-camx // 64) + (level_length * (-camy // 64))
        if (22 >= level[self.index] >= 21 or level[self.index] == 25):
            new_entity = entity(images.tile_key[level[self.index]], (camx - self.rect.x), \
            (camy - self.rect.y))
            all_entitys.add(new_entity)
            if level[self.index] == 22:
                level[self.index] = 23
            elif level[self.index] == 21:
                level[self.index] = 24
            elif level[self.index] == 25:
                level[self.index] = 27
        self.image = images.tile_key[level[self.index]]
        self.rect.x = self.tilex_pos - (-camx % 64)
        self.rect.y = self.tiley_pos - (-camy % 64)

class entity(pygame.sprite.Sprite):
    def __init__(self, pic, x, y):
        pygame.sprite.Sprite.__init__(self)
        self.image = pic
        self.height = self.image.get_height() // 2
        self.width = self.image.get_width() // 2
        self.rect = pygame.Rect(0, 0, self.width * 2, self.height * 2)
        self.x = x + 64 * 6
        self.y = y + 64 * 5
        self.yspeed = 0
        if self.image != images.cyberbot["cyberbot1"]:
            self.offset = self.width * 2
            self.xspeed = 5
            self.health = 20
        else:
            self.offset = -self.width
            self.xspeed = 5
            self.health = 300
            self.jump = 0

    def update(self):
        if self.image != images.dish:
            self.yspeed -= 2
        if self.image != images.robo and self.image != images.dish:
            self.jump += (frame == 0)
            if self.jump == 3:
                self.yspeed += 30
                self.jump = 0
                if playerx > self.x:
                    self.xspeed = abs(self.xspeed)
                else:
                    self.xspeed = -abs(self.xspeed)
            self.image = images.cyberbot[f"cyberbot{(frame // 3)}"]
        self.x += self.xspeed
        if any_collided(self.x, self.y + 15, self.height, self.width):
            self.x -= self.xspeed
            self.xspeed = -self.xspeed
        self.y += self.yspeed
        if any_collided(self.x, self.y + 15, self.height, self.width):
            self.y -= self.yspeed
            self.yspeed = 0
        self.rect.center = (self.x, self.y)
        if self.xspeed < 0:
            goto(self.x + self.offset, self.y, self.image)
        else:
            goto(self.x + self.offset, self.y, pygame.transform.flip(self.image, True, False))
        if self.health <= 0:
            self.kill()

class lazer(pygame.sprite.Sprite):
    def __init__(self, x, y,flip):
        pygame.sprite.Sprite.__init__(self)
        self.image = images.lazer_image
        self.x = x + 60
        self.y = y - 18
        self.flip = flip
        self.width = self.image.get_width()
        self.rect = self.image.get_rect()
        if self.flip  == "left":
            self.speed = lazer_speed
        else:
            self.speed = -lazer_speed

    def update(self):
        self.x += self.speed
        self.rect.center = (self.x, self.y)
        goto(self.x + self.width, self.y, self.image)
        self.x_fix = 480 - self.x
        self.y_fix = 294 - self.y
        self.hit = pygame.sprite.spritecollide(self, all_entitys, False)
        for enemy in self.hit:
            enemy.health -= lazer_damage
            self.kill()
        if tile_solididy[level[tile_index_at(self.x_fix + 64, self.y_fix)]] == "s":
            self.kill()

make_tiles()
while playing:
    keep_going = True
    batterys_earned =  player_xspeed = player_yspeed = 0
    lives = 5
    if world != 0:
        upgrade_gun()
    load_level(world)
    while keep_going:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit

        #player movement
        key = pygame.key.get_pressed()
        move_player()
        if lives <= 0:
            batterys_earned = 0
            world -= 1
            keep_going = False
        if playery - half_height <= -camy_min - 720 // 2:
            lives -= 1
            respawn()
        #setting player bounds
        camx = playerx
        camy = playery
        if camx > 0:
            camx = 0
        if camy > -64:
            camy = -64
        if camx < -camx_min:
            camx = -camx_min
        if camy < -camy_min:
            camy = -camy_min

        screen.fill((255, 255, 255))
        all_tiles.update()
        all_entitys.update()
        all_lazers.update()
        all_tiles.draw(screen)
        if jump == 0:
            player_image = "jumping"
        elif moving:
            player_image = f"walk{(frame // 3)}"
        else:
            player_image = "idle"
        if flip == "left":
            goto(playerx,playery, images.left_player[player_image])
        else:
            goto(playerx,playery, images.right_player[player_image])

        text = font.render(f"Lives:{lives}   Batterys:{batterys_earned}   Level:0{world}", True, (0, 0, 0))
        screen.blit(text, (32, 32))
        clock.tick(30)
        pygame.display.flip()
        frame += 1
        frame %= 30
        if frame % fire_rate == 0:
            can_shoot = True
    world += 1
pygame.quit()
