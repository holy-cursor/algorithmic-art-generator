import pygame
import numpy as np
import math
import random
from PIL import Image
import os
import time

class AlgorithmicArtGenerator:
    def __init__(self, width=800, height=600):
        pygame.init()
        self.width = width
        self.height = height
        self.screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption("Algorithmic Art Generator")
        self.clock = pygame.time.Clock()
        self.running = True
        
        # Color palettes
        self.palettes = {
            'sunset': [(255, 94, 77), (255, 154, 0), (255, 206, 84), (255, 255, 255)],
            'ocean': [(0, 20, 40), (0, 60, 100), (0, 120, 150), (0, 200, 200)],
            'forest': [(20, 40, 20), (40, 80, 40), (80, 120, 80), (120, 160, 120)],
            'cosmic': [(20, 0, 40), (60, 0, 80), (120, 0, 120), (200, 100, 200)],
            'fire': [(40, 0, 0), (120, 20, 0), (200, 60, 0), (255, 120, 0)]
        }
        
        self.current_palette = 'sunset'
        self.current_algorithm = 'perlin'
        
    def perlin_noise_art(self, scale=0.01, octaves=6, persistence=0.5, lacunarity=2.0):
        """Generate art using Perlin noise (custom implementation)"""
        surface = pygame.Surface((self.width, self.height))
        
        def fade(t):
            return t * t * t * (t * (t * 6 - 15) + 10)
        
        def lerp(t, a, b):
            return a + t * (b - a)
        
        def grad(hash, x, y):
            h = hash & 15
            u = x if h < 8 else y
            v = y if h < 4 else (x if h == 12 or h == 14 else 0)
            return (u if (h & 1) == 0 else -u) + (v if (h & 2) == 0 else -v)
        
        def noise(x, y):
            X = int(x) & 255
            Y = int(y) & 255
            x -= int(x)
            y -= int(y)
            u = fade(x)
            v = fade(y)
            
            # Hash coordinates
            n00 = grad(self.p[X + self.p[Y]], x, y)
            n01 = grad(self.p[X + self.p[Y + 1]], x, y - 1)
            n10 = grad(self.p[X + 1 + self.p[Y]], x - 1, y)
            n11 = grad(self.p[X + 1 + self.p[Y + 1]], x - 1, y - 1)
            
            return lerp(v, lerp(u, n00, n10), lerp(u, n01, n11))
        
        # Initialize permutation table
        self.p = list(range(256))
        random.shuffle(self.p)
        self.p += self.p  # Duplicate for wrapping
        
        for x in range(self.width):
            for y in range(self.height):
                # Generate noise value
                noise_value = noise(x * scale, y * scale)
                
                # Normalize to 0-1 range
                noise_value = (noise_value + 1) / 2
                
                # Map to color palette
                color_index = int(noise_value * (len(self.palettes[self.current_palette]) - 1))
                color = self.palettes[self.current_palette][color_index]
                
                # Add some variation
                variation = int(noise_value * 50)
                color = tuple(max(0, min(255, c + variation)) for c in color)
                
                surface.set_at((x, y), color)
        
        return surface
    
    def mandelbrot_fractal(self, max_iter=100, zoom=1.0, offset_x=0, offset_y=0):
        """Generate Mandelbrot set fractal"""
        surface = pygame.Surface((self.width, self.height))
        
        for x in range(self.width):
            for y in range(self.height):
                # Map pixel coordinates to complex plane
                zx = (x - self.width / 2) / (0.5 * zoom * self.width) + offset_x
                zy = (y - self.height / 2) / (0.5 * zoom * self.height) + offset_y
                
                c = complex(zx, zy)
                z = 0
                iter_count = 0
                
                # Mandelbrot iteration
                while abs(z) < 2 and iter_count < max_iter:
                    z = z * z + c
                    iter_count += 1
                
                # Color based on iteration count
                if iter_count == max_iter:
                    color = (0, 0, 0)  # Inside the set
                else:
                    # Smooth coloring
                    smooth_iter = iter_count + 1 - math.log(math.log(abs(z))) / math.log(2)
                    color_index = int(smooth_iter * 3) % len(self.palettes[self.current_palette])
                    color = self.palettes[self.current_palette][color_index]
                    
                    # Add brightness variation
                    brightness = int((smooth_iter % 1) * 255)
                    color = tuple(min(255, c + brightness) for c in color)
                
                surface.set_at((x, y), color)
        
        return surface
    
    def julia_fractal(self, max_iter=100, zoom=1.0, c_real=-0.7, c_imag=0.27015):
        """Generate Julia set fractal"""
        surface = pygame.Surface((self.width, self.height))
        c = complex(c_real, c_imag)
        
        for x in range(self.width):
            for y in range(self.height):
                # Map pixel coordinates to complex plane
                zx = (x - self.width / 2) / (0.5 * zoom * self.width)
                zy = (y - self.height / 2) / (0.5 * zoom * self.height)
                
                z = complex(zx, zy)
                iter_count = 0
                
                # Julia iteration
                while abs(z) < 2 and iter_count < max_iter:
                    z = z * z + c
                    iter_count += 1
                
                # Color based on iteration count
                if iter_count == max_iter:
                    color = (0, 0, 0)
                else:
                    smooth_iter = iter_count + 1 - math.log(math.log(abs(z))) / math.log(2)
                    color_index = int(smooth_iter * 3) % len(self.palettes[self.current_palette])
                    color = self.palettes[self.current_palette][color_index]
                    
                    brightness = int((smooth_iter % 1) * 255)
                    color = tuple(min(255, c + brightness) for c in color)
                
                surface.set_at((x, y), color)
        
        return surface
    
    def cellular_automata(self, rule=30, generations=300):
        """Generate cellular automata pattern"""
        surface = pygame.Surface((self.width, self.height))
        surface.fill((0, 0, 0))
        
        # Initialize first row randomly
        row = [random.randint(0, 1) for _ in range(self.width)]
        
        for gen in range(min(generations, self.height)):
            # Draw current row
            for x in range(self.width):
                if row[x]:
                    color = self.palettes[self.current_palette][gen % len(self.palettes[self.current_palette])]
                    surface.set_at((x, gen), color)
            
            # Generate next row using rule
            new_row = [0] * self.width
            for x in range(self.width):
                # Get neighborhood
                left = row[(x - 1) % self.width]
                center = row[x]
                right = row[(x + 1) % self.width]
                
                # Convert to rule index
                pattern = (left << 2) | (center << 1) | right
                new_row[x] = (rule >> pattern) & 1
            
            row = new_row
        
        return surface
    
    def spiral_pattern(self, num_spirals=5, tightness=0.1):
        """Generate spiral patterns"""
        surface = pygame.Surface((self.width, self.height))
        surface.fill((0, 0, 0))
        
        center_x, center_y = self.width // 2, self.height // 2
        max_radius = min(self.width, self.height) // 2
        
        for spiral in range(num_spirals):
            angle_offset = (2 * math.pi * spiral) / num_spirals
            
            for angle in np.linspace(0, 20 * math.pi, 2000):
                radius = tightness * angle
                if radius > max_radius:
                    break
                
                x = int(center_x + radius * math.cos(angle + angle_offset))
                y = int(center_y + radius * math.sin(angle + angle_offset))
                
                if 0 <= x < self.width and 0 <= y < self.height:
                    # Color based on angle and radius
                    color_index = int((angle + radius) * 0.1) % len(self.palettes[self.current_palette])
                    color = self.palettes[self.current_palette][color_index]
                    
                    # Add some transparency effect
                    alpha = int(255 * (1 - radius / max_radius))
                    color = tuple(min(255, c + alpha // 4) for c in color)
                    
                    surface.set_at((x, y), color)
        
        return surface
    
    def voronoi_pattern(self, num_points=50):
        """Generate Voronoi diagram pattern"""
        surface = pygame.Surface((self.width, self.height))
        
        # Generate random points
        points = [(random.randint(0, self.width), random.randint(0, self.height)) 
                 for _ in range(num_points)]
        
        for x in range(self.width):
            for y in range(self.height):
                # Find closest point
                min_dist = float('inf')
                closest_point = 0
                
                for i, (px, py) in enumerate(points):
                    dist = math.sqrt((x - px)**2 + (y - py)**2)
                    if dist < min_dist:
                        min_dist = dist
                        closest_point = i
                
                # Color based on closest point
                color_index = closest_point % len(self.palettes[self.current_palette])
                color = self.palettes[self.current_palette][color_index]
                
                # Add distance-based variation
                variation = int(min_dist * 2) % 100
                color = tuple(max(0, min(255, c + variation)) for c in color)
                
                surface.set_at((x, y), color)
        
        return surface
    
    def generate_random_variation(self):
        """Generate a random variation of the current algorithm"""
        if self.current_algorithm == 'perlin':
            scale = random.uniform(0.005, 0.02)
            octaves = random.randint(3, 8)
            return self.perlin_noise_art(scale, octaves)
        
        elif self.current_algorithm == 'mandelbrot':
            zoom = random.uniform(0.5, 3.0)
            offset_x = random.uniform(-0.5, 0.5)
            offset_y = random.uniform(-0.5, 0.5)
            return self.mandelbrot_fractal(zoom=zoom, offset_x=offset_x, offset_y=offset_y)
        
        elif self.current_algorithm == 'julia':
            zoom = random.uniform(0.5, 3.0)
            c_real = random.uniform(-1, 1)
            c_imag = random.uniform(-1, 1)
            return self.julia_fractal(zoom=zoom, c_real=c_real, c_imag=c_imag)
        
        elif self.current_algorithm == 'cellular':
            rule = random.randint(0, 255)
            return self.cellular_automata(rule=rule)
        
        elif self.current_algorithm == 'spiral':
            num_spirals = random.randint(3, 8)
            tightness = random.uniform(0.05, 0.2)
            return self.spiral_pattern(num_spirals, tightness)
        
        elif self.current_algorithm == 'voronoi':
            num_points = random.randint(20, 100)
            return self.voronoi_pattern(num_points)
    
    def save_image(self, surface, filename=None):
        """Save the current surface as PNG"""
        if filename is None:
            timestamp = int(time.time())
            filename = f"art_{self.current_algorithm}_{timestamp}.png"
        
        # Convert pygame surface to PIL image
        image_string = pygame.image.tostring(surface, 'RGB')
        pil_image = Image.frombytes('RGB', (self.width, self.height), image_string)
        pil_image.save(filename)
        print(f"Art saved as {filename}")
    
    def draw_ui(self):
        """Draw the user interface"""
        font = pygame.font.Font(None, 24)
        
        # Algorithm selection
        algorithms = ['perlin', 'mandelbrot', 'julia', 'cellular', 'spiral', 'voronoi']
        for i, alg in enumerate(algorithms):
            color = (255, 255, 255) if alg == self.current_algorithm else (128, 128, 128)
            text = font.render(f"{i+1}. {alg.upper()}", True, color)
            self.screen.blit(text, (10, 10 + i * 25))
        
        # Palette selection
        palettes = list(self.palettes.keys())
        for i, palette in enumerate(palettes):
            color = (255, 255, 255) if palette == self.current_palette else (128, 128, 128)
            text = font.render(f"{chr(97+i)}. {palette.upper()}", True, color)
            self.screen.blit(text, (200, 10 + i * 25))
        
        # Instructions
        instructions = [
            "Press 1-6: Select algorithm",
            "Press a-e: Select palette", 
            "Press SPACE: Generate new art",
            "Press R: Random variation",
            "Press S: Save image",
            "Press ESC: Quit"
        ]
        
        for i, instruction in enumerate(instructions):
            text = font.render(instruction, True, (200, 200, 200))
            self.screen.blit(text, (400, 10 + i * 25))
    
    def run(self):
        """Main game loop"""
        current_art = None
        
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.running = False
                    
                    # Algorithm selection
                    elif pygame.K_1 <= event.key <= pygame.K_6:
                        algorithms = ['perlin', 'mandelbrot', 'julia', 'cellular', 'spiral', 'voronoi']
                        self.current_algorithm = algorithms[event.key - pygame.K_1]
                        current_art = None  # Force regeneration
                    
                    # Palette selection
                    elif pygame.K_a <= event.key <= pygame.K_e:
                        palettes = list(self.palettes.keys())
                        if event.key - pygame.K_a < len(palettes):
                            self.current_palette = palettes[event.key - pygame.K_a]
                            current_art = None  # Force regeneration
                    
                    # Generate new art
                    elif event.key == pygame.K_SPACE:
                        current_art = None  # Force regeneration
                    
                    # Random variation
                    elif event.key == pygame.K_r:
                        current_art = self.generate_random_variation()
                    
                    # Save image
                    elif event.key == pygame.K_s:
                        if current_art:
                            self.save_image(current_art)
            
            # Generate art if needed
            if current_art is None:
                print(f"Generating {self.current_algorithm} art with {self.current_palette} palette...")
                
                if self.current_algorithm == 'perlin':
                    current_art = self.perlin_noise_art()
                elif self.current_algorithm == 'mandelbrot':
                    current_art = self.mandelbrot_fractal()
                elif self.current_algorithm == 'julia':
                    current_art = self.julia_fractal()
                elif self.current_algorithm == 'cellular':
                    current_art = self.cellular_automata()
                elif self.current_algorithm == 'spiral':
                    current_art = self.spiral_pattern()
                elif self.current_algorithm == 'voronoi':
                    current_art = self.voronoi_pattern()
            
            # Draw everything
            if current_art:
                self.screen.blit(current_art, (0, 0))
            self.draw_ui()
            
            pygame.display.flip()
            self.clock.tick(60)
        
        pygame.quit()

if __name__ == "__main__":
    generator = AlgorithmicArtGenerator()
    generator.run()
