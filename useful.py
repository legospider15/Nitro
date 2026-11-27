import pygame

pygame.init()
level = []
tile_key = []
camx = camy = 0
level_length = level_height = 40
tile_size = 64

#these are some useful funtions

def rle(thing):
    loop = -1
    item = thing[0]
    new_list = []
    for i in range(len(thing)):
        if thing[i] != item:
            new_list.append(loop + 1)
            new_list.append(item)
            loop = 0
            item = thing[i]
        else:
            loop += 1
    new_list.append(loop + 1)
    new_list.append(item)
    return new_list
        

def unrle(incode):
    new_list = []
    for i in range(0,len(incode),2):
        loop = incode[i]
        item = incode[i + 1]
        new_list.extend([item] * loop)
    return new_list

def tile_index_at(x,y):
    return (x // tile_size) + (y // tile_size) * level_length + level_length 

class tile(pygame.sprite.Sprite):
    def __init__(self,tile_x_pos,tile_y_pos,tile):
        pygame.sprite.Sprite.__init__(self)
        self.image = tile_key[1]
        self.rect = self.image.get_rect()
        self.rect.x = self.rect.y = 0
        self.tile_x_pos = tile_x_pos
        self.tile_y_pos = tile_y_pos
        self.tile = tile
    
    def update(self):
        self.index = self.tile + (-camx // tile_size) + (level_length * (-camy // tile_size))
        self.image = tile_key[level[self.index]]
        self.rect.x = self.tile_x_pos - (-camx % tile_size) 
        self.rect.y = self.tile_y_pos - (-camy % tile_size)



