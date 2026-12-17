from pygame.draw import rect as draw_rect

class Button:
    def __init__(self, rect):
        self.rect = rect

    def hovering(self, mouse):
        if self.rect.collidepoint(mouse):
            return True
        else:
            return False

    def clicked(self, mouse, mb_down):
        if self.hovering(mouse) and 1 in mb_down:
            return True
        else:
            return False

    def render(self, surface, color, width=0):
        draw_rect(surface, color, self.rect, width)
