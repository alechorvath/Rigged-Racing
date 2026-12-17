import pygame

def get_frame(sheet, size, f):
    frame = pygame.Surface(size).convert()
    frame.fill((255, 0, 255))
    frame.blit(sheet, (size[0] * -f, 0))
    frame.set_colorkey((255, 0, 255))
    return frame

class Anim:
    def __init__(self, sheet, frame_size, frame_count):
        self.frames = []
        for f in range(frame_count):
            self.frames.append(get_frame(sheet, frame_size, f))
