import pygame
from random import randint

class Particle:
    def __init__(self, x, y, vel_x, vel_y, gravity, size, size_change):
        self.x = x
        self.y = y
        self.vel_x = vel_x
        self.vel_y = vel_y
        self.gravity = gravity
        self.size = size
        self.size_change = size_change

    def tick(self):
        self.x += self.vel_x
        self.vel_y += self.gravity
        self.y -= self.vel_y
        self.size += self.size_change

    def render(self, surface, camera):
        if self.size > 3:
            if randint(0, 2) == 0:
                color = (239, 125, 87)
            else:
                color = (177, 62, 83)
        elif self.size > 2:
            if randint(0, 1) == 0:
                color = (239, 125, 87)
            else:
                color = (177, 62, 83)
        else:
            if randint(0, 1) == 0:
                color = (255, 205, 117)
            else:
                color = (239, 125, 87)
        pygame.draw.ellipse(surface, color, pygame.Rect(self.x - self.size / 2 - camera.x, self.y - self.size / 2 - camera.y, self.size, self.size))

class ParticleSystem:
    def __init__(self, x, y, vel_x, vel_y, gravity, size, size_change):
        self.x = x
        self.y = y
        self.vel_x = vel_x
        self.vel_y = vel_y
        self.gravity = gravity
        self.size = size
        self.size_change = size_change
        self.particles = []

    def append_particles(self, particles):
        for _ in range(particles):
            vel_x = randint(self.vel_x[0], self.vel_x[1]) / 100
            vel_y = randint(self.vel_y[0], self.vel_y[1]) / 100
            self.particles.append(Particle(self.x, self.y, vel_x, vel_y, self.gravity, self.size, self.size_change))

    def tick(self):
        for particle in self.particles:
            particle.tick()
            if particle.size <= 0:
                self.particles.pop(self.particles.index(particle))

    def render(self, surface, camera):
        for particle in self.particles:
            particle.render(surface, camera)
