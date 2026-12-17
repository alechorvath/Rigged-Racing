import pygame.font
from pygame.locals import BLEND_RGB_MULT, BLEND_RGB_ADD

pygame.font.init()

def render(surface, color, text, font, size, x_y, cx=False, cy=False, ol=(0, (0, 0, 0)), alpha=255):
    load_font = pygame.font.Font(f'data/fonts/{font}', size)
    rend_text = load_font.render(text, True, pygame.Color(color))
    rend_text.set_alpha(alpha)
    if cx:
        text_rect = rend_text.get_rect()
        x = x_y[0] - text_rect.width / 2
    else:
        x = x_y[0]
    if cy:
        text_rect = rend_text.get_rect()
        y = x_y[1] - text_rect.height / 2
    else:
        y = x_y[1]
    if ol[0] > 0:
        ol_rend_text = pygame.transform.scale(rend_text, rend_text.get_size())
        ol_rend_text.fill((0, 0, 0), special_flags=BLEND_RGB_MULT)
        ol_rend_text.fill(ol[1], special_flags=BLEND_RGB_ADD)
        surface.blit(ol_rend_text, (x + ol[0], y))
        surface.blit(ol_rend_text, (x, y + ol[0]))
        surface.blit(ol_rend_text, (x - ol[0], y))
        surface.blit(ol_rend_text, (x, y - ol[0]))
    surface.blit(rend_text, (x, y))
