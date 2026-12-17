import pygame
from pygame.locals import *
import sys
import time
import math
import random
import sprite
import ui
import text
import particles

pygame.init()
pygame.mixer.pre_init(44100, 16, 2, 4096)
pygame.mixer.set_num_channels(32)
pygame.mixer.init()

pygame.display.set_caption("Rigged Racing")
pygame.display.set_icon(pygame.image.load('data/imgs/car_icon.png'))
win_w, win_h = 1280, 720
window = pygame.display.set_mode((win_w, win_h))
'''win_w, win_h = 1920, 1080
window = pygame.display.set_mode((win_w, win_h), FULLSCREEN)'''
dsp_w, dsp_h = 480, 270
display = pygame.Surface((dsp_w, dsp_h))
clock = pygame.time.Clock()

# GLOBAL
global camera, items, car_imgs, car_ol, barrel, barrel_spilled, bear_trap, grab_sfx, barrel_spill_sfx, boost_sfx
global screech_sfx, bt_close_sfx, bear_trap_closed, gas_can, bg_music, lap_sfx, finish_sfx

# CLASSES
class Car:
    def __init__(self, pos, speed):
        self.x, self.y = pos
        self.norm_speed = speed
        self.speed = speed
        self.boosting = False
        self.boost_wait = random.randint(30, 50) / 10
        self.boost_dur = random.randint(15, 30) / 10
        self.last_boost = time.time()
        self.affected = False
        self.affect_time = 0
        self.affected_time = 0
        self.particles = particles.ParticleSystem(self.x, self.y, (-64, 64), (0, 0), 0, 8, -1)

    def tick(self):
        self.y -= self.speed
        if not self.boosting and time.time() - self.last_boost > self.boost_wait:
            if not self.affected:
                self.boosting = True
                self.boost_wait = random.randint(30, 50) / 10
                self.boost_dur = random.randint(15, 30) / 10
                self.last_boost = time.time()
                boost_sfx.play()
            else:
                self.last_boost = time.time()
        elif self.boosting and time.time() - self.last_boost > self.boost_dur:
            self.boosting = False
            self.last_boost = time.time()
        if self.boosting:
            self.y -= self.speed * 0.1
            self.particles.append_particles(4)
        for item in items:
            car_rect = pygame.Rect(self.x - 7, self.y - camera.y - 12, 14, 24)
            item_rect = pygame.Rect(item.x - camera.x - item.w / 2, item.y - camera.y - item.h / 2, item.w, item.h)
            if car_rect.colliderect(item_rect) and item.ungrabbed and not self.affected:
                if item.name == 'barrel':
                    self.speed *= 0.5
                    self.affect_time = 1
                    screech_sfx.play()
                elif item.name == 'bear_trap':
                    self.speed = 0
                    self.affect_time = 1
                    bt_close_sfx.play()
                elif item.name == 'gas_can':
                    self.speed *= 1.5
                    self.affect_time = 1
                    item.despawn = True
                    boost_sfx.play()
                self.affected_time = time.time()
                self.affected = True
                self.boosting = False
                self.last_boost = time.time()
            if self.affected and time.time() - self.affected_time >= self.affect_time:
                self.speed = self.norm_speed
                self.affected = False
                self.affect_time = 0
                self.affected_time = 0
                self.last_boost = time.time()
        self.particles.x, self.particles.y = self.x, self.y
        self.particles.tick()

    def render(self, colors, highlight=False):
        self.particles.render(display, camera)
        if self.affected and self.speed != 0 and self.speed < self.norm_speed:
            ang = (time.time() - self.affected_time) * 360
        else:
            ang = 0
        ol_image = scale_image(car_ol, 1)
        ol_image.fill((0, 0, 0), special_flags=BLEND_RGB_MULT)
        if highlight:
            ol_image.fill((244, 244, 244), special_flags=BLEND_RGB_ADD)
        else:
            ol_image.fill((26, 28, 44), special_flags=BLEND_RGB_ADD)
        render_image(ol_image, (self.x + 1, self.y), angle=ang, scroll=True)
        render_image(ol_image, (self.x, self.y + 1), angle=ang, scroll=True)
        render_image(ol_image, (self.x - 1, self.y), angle=ang, scroll=True)
        render_image(ol_image, (self.x, self.y - 1), angle=ang, scroll=True)
        for i, image in enumerate(car_imgs):
            colored_image = scale_image(image, 1)
            if i != 0:
                colored_image = scale_image(image, 1)
                colored_image.fill(colors[i - 1], special_flags=BLEND_RGB_ADD)
            render_image(colored_image, (self.x, self.y), angle=ang, scroll=True)
        # pygame.draw.rect(display, (255, 0, 0), pygame.Rect(self.x - camera.x - 7, self.y - camera.y - 12, 14, 24), 1)

class Item:
    def __init__(self, pos, name):
        self.x, self.y = pos
        if name == 'barrel':
            self.w, self.h = 24, 24
        elif name == 'bear_trap':
            self.w, self.h = 32, 32
        elif name == 'gas_can':
            self.w, self.h = 24, 24
        self.name = name
        self.grabbed = False
        self.ungrabbed = False
        self.ungrab_time = 0
        if name == 'barrel':
            self.despawn_time = 3
        elif name == 'bear_trap':
            self.despawn_time = 1.4
        elif name == 'gas_can':
            self.despawn_time = 3
        self.despawn = False

    def tick(self, mouse, mb_down, mb_up):
        if (self.ungrabbed and time.time() - self.ungrab_time >= self.despawn_time) or (self.y - camera.y > 640 and not self.grabbed and not self.ungrabbed):
            self.despawn = True
        item_rect = pygame.Rect(self.x - camera.x, self.y - camera.y, self.w, self.h)
        mouse_rect = pygame.Rect(mouse.x, mouse.y, 24, 24)
        if item_rect.colliderect(mouse_rect) and 1 in mb_down and not self.grabbed and not self.ungrabbed:
            self.grabbed = True
            if self.name == 'barrel':
                grab_sfx.play()
            elif self.name == 'bear_trap':
                grab_sfx.play()
            elif self.name == 'gas_can':
                pass
        elif self.grabbed:
            if 1 in mb_up:
                self.grabbed = False
                self.ungrabbed = True
                self.ungrab_time = time.time()
                if self.name == 'barrel':
                    self.w, self.h = 48, 22
                    barrel_spill_sfx.play()
                elif self.name == 'bear_trap':
                    pass
                elif self.name == 'gas_can':
                    pass
            else:
                self.x = mouse.x + camera.x
                self.y = mouse.y + camera.y

    def render(self):
        if self.name == 'barrel':
            if self.ungrabbed:
                render_image(barrel_spilled, (self.x, self.y), cx=True, cy=True, scroll=True)
            else:
                if self.grabbed:
                    render_image(barrel, (self.x, self.y), cx=True, cy=True, scroll=True, ol=(1, (244, 244, 244)))
                else:
                    render_image(barrel, (self.x, self.y), cx=True, cy=True, scroll=True, ol=(1, (244, 244, 244)))
        elif self.name == 'bear_trap':
            if self.ungrabbed:
                render_image(bear_trap_closed, (self.x, self.y), cx=True, cy=True, scroll=True, ol=(1, (26, 28, 44)))
            else:
                if self.grabbed:
                    render_image(bear_trap, (self.x, self.y), cx=True, cy=True, scroll=True, ol=(1, (244, 244, 244)))
                else:
                    render_image(bear_trap, (self.x, self.y), cx=True, cy=True, scroll=True, ol=(1, (244, 244, 244)))
        elif self.name == 'gas_can':
            if self.ungrabbed:
                render_image(gas_can, (self.x, self.y), cx=True, cy=True, scroll=True)
            else:
                if self.grabbed:
                    render_image(gas_can, (self.x, self.y), cx=True, cy=True, scroll=True, ol=(1, (244, 244, 244)))
                else:
                    render_image(gas_can, (self.x, self.y), cx=True, cy=True, scroll=True, ol=(1, (244, 244, 244)))
        # pygame.draw.rect(display, (255, 0, 0), pygame.Rect(self.x - camera.x - self.w / 2, self.y - camera.y - self.h / 2, self.w, self.h), 1)

# FUNCTIONS
def get_mouse():
    mouse = pygame.Vector2(pygame.mouse.get_pos())
    mouse.x = math.floor(mouse.x * (dsp_w / win_w))
    mouse.y = math.floor(mouse.y * (dsp_h / win_h))
    return mouse

def load_image(path):
    image = pygame.image.load(f'data/imgs/{path}').convert_alpha()
    return image

def scale_image(image, scale):
    return pygame.transform.scale(image, (image.get_width() * scale, image.get_height() * scale))

def render_image(image, pos, angle=None, cx=False, cy=False, scroll=False, ol=(0, (26, 28, 44))):
    x, y = pos
    if angle is not None:
        image = pygame.transform.rotate(image, angle)
        x -= image.get_width() / 2
        y -= image.get_height() / 2
    if cx:
        x -= image.get_width() / 2
    if cy:
        y -= image.get_height() / 2
    if scroll:
        x -= camera.x
        y -= camera.y
    if ol[0] > 0:
        ol_image = scale_image(image, 1)
        ol_image.fill((26, 28, 44), special_flags=BLEND_RGB_MULT)
        ol_image.fill(ol[1], special_flags=BLEND_RGB_ADD)
        display.blit(ol_image, (x + ol[0], y))
        display.blit(ol_image, (x, y + ol[0]))
        display.blit(ol_image, (x - ol[0], y))
        display.blit(ol_image, (x, y - ol[0]))
    display.blit(image, (x, y))

def load_sound(path, volume=1.0):
    sound = pygame.mixer.Sound(f'data/{path}')
    sound.set_volume(volume)
    return sound

def shadow_x(x, diff):
    return (x - dsp_w / 2) * diff + dsp_w / 2

def shadow_y(y, diff):
    return (y - dsp_h / 2) * diff + dsp_h / 2

def sort_by_y(pos):
    return pos.y

# LOOPS
def menu():
    in_menu = True

    # IMAGES
    global car_imgs, car_ol
    track = load_image('track.png')
    car_imgs = [load_image('car_0.png'), load_image('car_1.png'), load_image('car_2.png'), load_image('car_3.png')]
    car_ol = load_image('car_ol.png')
    goal = load_image('goal.png')

    # MUSIC
    global bg_music
    bg_music = load_sound('music/bg.wav', 0.33)

    # VARIABLES
    global camera
    start = ui.Button(pygame.Rect(dsp_w / 2 - 36, dsp_h / 2 - 16, 72, 32))
    tutorial = ui.Button(pygame.Rect(dsp_w / 2 - 106 / 2, dsp_h * 0.66 - 16, 106, 32))
    car = Car((dsp_w / 2, dsp_h * 0.8), 0)
    camera = pygame.Vector2(0, 0)
    show_tutorial = False

    bg_music.play(-1)

    while in_menu:
        mb_down = []
        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == MOUSEBUTTONDOWN:
                mb_down.append(event.button)

        mouse = get_mouse()

        if start.clicked(mouse, mb_down):
            in_menu = False
        if tutorial.clicked(mouse, mb_down):
            show_tutorial = True

        # display.fill((26, 28, 44))
        render_image(track, (0, 0))
        car.render([(177, 62, 83), (93, 39, 93), (239, 125, 87)])
        render_image(goal, (dsp_w / 2, 80), cx=True, cy=True)
        if not show_tutorial:
            pygame.draw.rect(display, (26, 28, 44), pygame.Rect(dsp_w / 2 - 36 - 2, dsp_h / 2 - 16 - 2, 72 + 4, 32 + 4), 4)
            if start.hovering(mouse):
                c = int(255/2)
                start.render(display, (c, c, c), 2)
            else:
                start.render(display, (244, 244, 244), 2)

            pygame.draw.rect(display, (26, 28, 44), pygame.Rect(dsp_w / 2 - 106 / 2 - 2, dsp_h * 0.66 - 16 - 2, 106 + 4, 32 + 4), 4)
            if tutorial.hovering(mouse):
                c = int(255 / 2)
                tutorial.render(display, (c, c, c), 2)
            else:
                tutorial.render(display, (244, 244, 244), 2)

            text.render(display, (244, 244, 244), "Rigged Racing", 'fibberish.ttf', 32,
                        (dsp_w / 2, 62), cx=True,
                        cy=True, ol=(2, (26, 28, 44)))
            text.render(display, (244, 244, 244), "Start", 'fibberish.ttf', 32,
                        (dsp_w / 2 - 1, dsp_h / 2 + 2), cx=True,
                        cy=True)
            text.render(display, (244, 244, 244), "Tutorial", 'fibberish.ttf', 32,
                        (dsp_w / 2 - 1, dsp_h * 0.66 + 3), cx=True,
                        cy=True)
        else:
            if pygame.key.get_pressed()[K_ESCAPE]:
                show_tutorial = False
            text.render(display, (244, 244, 244), "Grab objects: Left Mouse Button", 'fibberish.ttf', 16,
                        (dsp_w / 2, dsp_h * 0.3), cx=True,
                        cy=True, ol=(1, (26, 28, 44)))
            text.render(display, (244, 244, 244), "Change View: Right Mouse Button", 'fibberish.ttf', 16,
                        (dsp_w / 2, dsp_h * 0.4), cx=True,
                        cy=True, ol=(1, (26, 28, 44)))
            text.render(display, (244, 244, 244), "Oil Barrel: Slows Cars For 3 Seconds", 'fibberish.ttf', 16,
                        (dsp_w / 2, dsp_h * 0.5), cx=True,
                        cy=True, ol=(1, (26, 28, 44)))
            text.render(display, (244, 244, 244), "Bear Trap: Stops Cars For 1 Second", 'fibberish.ttf', 16,
                        (dsp_w / 2, dsp_h * 0.6), cx=True,
                        cy=True, ol=(1, (26, 28, 44)))
            text.render(display, (244, 244, 244), "Gas Can: Boosts Car For 1 Second", 'fibberish.ttf', 16,
                        (dsp_w / 2, dsp_h * 0.7), cx=True,
                        cy=True, ol=(1, (26, 28, 44)))
            text.render(display, (26, 28, 44), "PRESS ESCAPE TO RETURN TO MENU", 'fibberish.ttf', 16,
                        (dsp_w / 2, dsp_h * 0.9), cx=True,
                        cy=True, ol=(1, (244, 244, 244)))

        window.blit(pygame.transform.scale(display, window.get_size()), (0, 0))
        pygame.display.flip()
        clock.tick()

    game()

def game():
    in_game = True

    # IMAGES
    global car_imgs, car_ol, barrel, barrel_spilled, bear_trap, bear_trap_closed, gas_can
    car_imgs = [load_image('car_0.png'), load_image('car_1.png'), load_image('car_2.png'), load_image('car_3.png')]
    car_ol = load_image('car_ol.png')
    track = load_image('track.png')
    hover = load_image('hover.png')
    grab = load_image('grab.png')
    barrel = load_image('barrel.png')
    barrel_spilled = load_image('barrel_spilled.png')
    bear_trap = load_image('bear_trap.png')
    bear_trap_closed = load_image('bear_trap_closed.png')
    car_icon_imgs = [load_image('car_icon_0.png'), load_image('car_icon_1.png'), load_image('car_icon_2.png'),
                     load_image('car_icon_3.png')]
    car_icon_ol = load_image('car_icon_ol.png')
    gas_can = load_image('gas_can.png')
    goal = load_image('goal.png')

    # SFX
    global grab_sfx, barrel_spill_sfx, boost_sfx, screech_sfx, bt_close_sfx, lap_sfx, finish_sfx
    grab_sfx = load_sound('sfx/grab.wav')
    barrel_spill_sfx = load_sound('sfx/barrel_spill.wav')
    boost_sfx = load_sound('sfx/boost.wav', 0.5)
    screech_sfx = load_sound('sfx/screech.wav', 0.5)
    bt_close_sfx = load_sound('sfx/bt_close.wav')
    lap_sfx = load_sound('sfx/lap.wav')
    finish_sfx = load_sound('sfx/finish.wav')

    # VARIABLES
    global camera, items
    true_camera = pygame.Vector2(0, -dsp_h * 0.5)
    camera = pygame.Vector2(0, -dsp_h * 0.5)
    cs = 5
    cars = [Car((169 + 47 * i, 0), random.randint(500, 525) / 100) for i in range(4)]
    cs = random.randint(480, 495) / 100
    cars[0].speed, cars[0].norm_speed = cs, cs
    car_colors = [[(177, 62, 83), (93, 39, 93), (239, 125, 87)], [(59, 93, 201), (41, 54, 111), (65, 166, 246)],
                  [(56, 183, 100), (37, 113, 121), (167, 240, 112)], [(239, 125, 87), (177, 62, 83), (255, 205, 117)]]
    # items = [Item((dsp_w - 32, -500), 'barrel')]
    # items = [Item((dsp_w - 32, -750), 'bear_trap'), Item((dsp_w - 32, -1750), 'barrel')]
    items = []
    track_1 = 0
    track_2 = -320
    place_names = ["1st", "2nd", "3rd", "4th", "5th", "6th", "7th", "8th"]
    place_colors = [(255, 205, 117), (239, 125, 87), (148, 176, 194), (244, 244, 244), (244, 244, 244), (244, 244, 244),
                    (244, 244, 244), (244, 244, 244)]
    true_cursor = get_mouse()
    cursor = get_mouse()
    places = [0, 1, 2, 3]
    item_time = time.time()
    laps = 0
    focus = 0
    lap_len = 10000
    old_laps = laps

    pygame.mouse.set_visible(False)
    pygame.event.set_grab(True)

    bg_music.set_volume(0.66)

    while in_game:
        mb_down = []
        mb_up = []
        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == MOUSEBUTTONDOWN:
                mb_down.append(event.button)
            elif event.type == MOUSEBUTTONUP:
                mb_up.append(event.button)

        mouse = get_mouse()
        true_cursor.x += (mouse.x - true_cursor.x) / 4
        true_cursor.y += (mouse.y - true_cursor.y) / 4
        cursor.x = int(true_cursor.x)
        cursor.y = int(true_cursor.y)

        if time.time() - item_time > 3 and laps != 3:
            if random.randint(0, 1) == 0:
                x = random.randint(24, 104)
            else:
                x = dsp_w - random.randint(24, 104)
            items.append(Item((x, camera.y - 64), random.choice(('barrel', 'bear_trap', 'gas_can'))))
            item_time = time.time()

        for i, item in enumerate(items):
            item.tick(cursor, mb_down, mb_up)
            if laps == 3:
                item.despawn = True
            if item.despawn:
                items.pop(i)

        for car in cars:
            car.tick()
        laps = math.floor(cars[0].y / -lap_len)
        if laps > 3:
            laps = 3
        if laps > old_laps:
            if laps == 3:
                finish_sfx.play()
                bg_music.set_volume(0.33)
            else:
                lap_sfx.play()
        old_laps = laps
        if laps == 3:
            if pygame.key.get_pressed()[K_SPACE]:
                in_game = False
            for car in cars:
                car.speed = 2
                car.boosting = False
                car.last_boost = time.time()
        '''print(cars[0].speed)
        print(cars[0].boosting)'''

        y_vals = []
        for i, car in enumerate(cars):
            y_vals.append(car)
        y_vals.sort(key=sort_by_y)
        places = [cars.index(car) for car in y_vals]

        if 3 in mb_down:
            if focus == 0:
                focus = 1
            else:
                focus = 0
        if focus:
            if places[0] == 0:
                camera_tar = int(cars[places[1]].y - dsp_h * 0.5)
            else:
                camera_tar = int(cars[places[0]].y - dsp_h * 0.5)
        else:
            camera_tar = int(cars[0].y - dsp_h * 0.5)
        true_camera.y += (camera_tar - camera.y) / 4
        camera.y = math.floor(true_camera.y)
        '''if track_1 - camera.y > 320:
            track_1 -= 320
        if track_2 - camera.y > 0:
            track_2 -= 320'''
        sy = 0 - camera.y
        track_1 = (sy % (320 * 2)) - 320
        sy = 320 - camera.y
        track_2 = (sy % (320 * 2)) - 320

        display.fill((26, 28, 44))
        render_image(track, (0, track_1))
        render_image(track, (0, track_2))
        if pygame.mouse.get_pressed()[0]:
            sx = shadow_x(cursor.x, 0.9)
            sy = shadow_y(cursor.y, 0.9)
            grab_shadow = scale_image(grab, 1)
            grab_shadow.fill((0, 0, 0), special_flags=BLEND_RGB_MULT)
            grab_shadow.fill((51, 60, 87), special_flags=BLEND_RGB_ADD)
            render_image(grab_shadow, (sx - 1, sy))
        else:
            sx = shadow_x(cursor.x, 0.9)
            sy = shadow_y(cursor.y, 0.9)
            hover_shadow = scale_image(hover, 1)
            hover_shadow.fill((0, 0, 0), special_flags=BLEND_RGB_MULT)
            hover_shadow.fill((51, 60, 87), special_flags=BLEND_RGB_ADD)
            render_image(hover_shadow, (sx, sy))
        for item in items:
            item.render()
        for car, colors in zip(cars, car_colors):
            if cars.index(car) == 0:
                car.render(colors, highlight=True)
            else:
                car.render(colors)
        # pygame.draw.rect(display, (255, 0, 0), pygame.Rect(mouse.x, mouse.y, 32, 32))
        # render_image(barrel, (dsp_w - 32, -500), scroll=True, ol=(1, (244, 244, 244)))
        render_image(goal, (dsp_w / 2, -lap_len), cx=True, cy=True, scroll=True)
        render_image(goal, (dsp_w / 2, -lap_len * 2), cx=True, cy=True, scroll=True)
        render_image(goal, (dsp_w / 2, -lap_len * 3), cx=True, cy=True, scroll=True)
        if pygame.mouse.get_pressed()[0]:
            render_image(grab, (true_cursor.x - 1, true_cursor.y), ol=(1, (244, 244, 244)))
        else:
            render_image(hover, (true_cursor.x, true_cursor.y), ol=(1, (244, 244, 244)))
        # pygame.draw.rect(display, (255, 0, 0), pygame.Rect(true_cursor.x, true_cursor.y, 24, 24), 1)
        x, y = 4, 12
        for c in range(4):
            text.render(display, place_colors[c], place_names[c], 'fibberish.ttf', 16, (x, y), cy=True, ol=(1, (26, 28, 44)))
            ol_image = scale_image(car_icon_ol, 1)
            ol_image.fill((0, 0, 0), special_flags=BLEND_RGB_MULT)
            if places[c] == 0:
                ol_image.fill((244, 244, 244), special_flags=BLEND_RGB_ADD)
            else:
                ol_image.fill((26, 28, 44), special_flags=BLEND_RGB_ADD)
            render_image(ol_image, (x + 28 + 1, y), cy=True)
            render_image(ol_image, (x + 28, y + 1), cy=True)
            render_image(ol_image, (x + 28 - 1, y), cy=True)
            render_image(ol_image, (x + 28, y - 1), cy=True)
            colors = car_colors[places[c]]
            # colors[1] = colors[2]
            for i, image in enumerate(car_icon_imgs):
                colored_image = scale_image(image, 1)
                if i != 0:
                    colored_image = scale_image(image, 1)
                    colored_image.fill(colors[i - 1], special_flags=BLEND_RGB_ADD)
                render_image(colored_image, (x + 28, y), cy=True)
            y += 22
        text.render(display, (244, 244, 244), f"Lap {laps}/3", 'fibberish.ttf', 16, (62, 12),
                    cy=True, ol=(1, (26, 28, 44)))
        if laps == 3:
            text.render(display, (244, 244, 244), f"FINISHED!", 'fibberish.ttf', 32, (dsp_w / 2, dsp_h * 0.33), cx=True,
                        cy=True, ol=(2, (26, 28, 44)))
            text.render(display, (244, 244, 244), place_names[places.index(0)] + " Place", 'fibberish.ttf', 32, (dsp_w / 2, dsp_h * 0.5), cx=True,
                        cy=True, ol=(2, (26, 28, 44)))
            text.render(display, (244, 244, 244), "Press Space To Restart", 'fibberish.ttf', 32,
                        (dsp_w / 2, dsp_h * 0.66), cx=True,
                        cy=True, ol=(2, (26, 28, 44)))

        window.blit(pygame.transform.scale(display, window.get_size()), (0, 0))
        pygame.display.flip()
        clock.tick(60)

    game()

if __name__ == '__main__':
    start_time = time.time()
    menu()
