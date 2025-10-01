from flask import Flask, render_template, request, jsonify, send_file
import numpy as np
import math
import random
from PIL import Image
import io
import base64
import time
import os
from datetime import datetime

app = Flask(__name__)

class AdvancedArtGenerator:
    def __init__(self, width=800, height=600):
        self.width = width
        self.height = height
        
        # Extended color palettes
        self.palettes = {
            'sunset': [(255, 94, 77), (255, 154, 0), (255, 206, 84), (255, 255, 255)],
            'ocean': [(0, 20, 40), (0, 60, 100), (0, 120, 150), (0, 200, 200)],
            'forest': [(20, 40, 20), (40, 80, 40), (80, 120, 80), (120, 160, 120)],
            'cosmic': [(20, 0, 40), (60, 0, 80), (120, 0, 120), (200, 100, 200)],
            'fire': [(40, 0, 0), (120, 20, 0), (200, 60, 0), (255, 120, 0)],
            'neon': [(0, 255, 0), (255, 0, 255), (0, 255, 255), (255, 255, 0)],
            'monochrome': [(0, 0, 0), (64, 64, 64), (128, 128, 128), (192, 192, 192), (255, 255, 255)],
            'aurora': [(0, 50, 25), (0, 100, 50), (0, 150, 75), (0, 200, 100), (0, 255, 125)],
            'volcano': [(20, 0, 0), (60, 0, 0), (100, 20, 0), (140, 40, 0), (180, 60, 0)],
            'ice': [(0, 50, 100), (50, 100, 150), (100, 150, 200), (150, 200, 255), (200, 250, 255)]
        }
        
        # Initialize permutation table for Perlin noise
        self.p = list(range(256))
        random.shuffle(self.p)
        self.p += self.p

    def perlin_noise_art(self, scale=0.01, octaves=6, persistence=0.5, lacunarity=2.0, palette='sunset'):
        """Enhanced Perlin noise with multiple octaves"""
        image = np.zeros((self.height, self.width, 3), dtype=np.uint8)
        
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
            
            n00 = grad(self.p[X + self.p[Y]], x, y)
            n01 = grad(self.p[X + self.p[Y + 1]], x, y - 1)
            n10 = grad(self.p[X + 1 + self.p[Y]], x - 1, y)
            n11 = grad(self.p[X + 1 + self.p[Y + 1]], x - 1, y - 1)
            
            return lerp(v, lerp(u, n00, n10), lerp(u, n01, n11))
        
        # Multi-octave noise
        for x in range(self.width):
            for y in range(self.height):
                noise_value = 0
                amplitude = 1
                frequency = 1
                
                for _ in range(octaves):
                    noise_value += amplitude * noise(x * scale * frequency, y * scale * frequency)
                    amplitude *= persistence
                    frequency *= lacunarity
                
                noise_value = (noise_value + 1) / 2
                color_index = int(noise_value * (len(self.palettes[palette]) - 1))
                color = self.palettes[palette][color_index]
                
                variation = int(noise_value * 50)
                color = tuple(max(0, min(255, c + variation)) for c in color)
                image[y, x] = color
        
        return image

    def mandelbrot_fractal(self, max_iter=100, zoom=1.0, offset_x=0, offset_y=0, palette='sunset'):
        """Enhanced Mandelbrot set with smooth coloring"""
        image = np.zeros((self.height, self.width, 3), dtype=np.uint8)
        palette = self.palettes[palette]
        
        for x in range(self.width):
            for y in range(self.height):
                zx = (x - self.width / 2) / (0.5 * zoom * self.width) + offset_x
                zy = (y - self.height / 2) / (0.5 * zoom * self.height) + offset_y
                
                c = complex(zx, zy)
                z = 0
                iter_count = 0
                
                while abs(z) < 2 and iter_count < max_iter:
                    z = z * z + c
                    iter_count += 1
                
                if iter_count == max_iter:
                    color = (0, 0, 0)
                else:
                    smooth_iter = iter_count + 1 - math.log(math.log(abs(z))) / math.log(2)
                    color_index = int(smooth_iter * 3) % len(palette)
                    color = palette[color_index]
                    brightness = int((smooth_iter % 1) * 255)
                    color = tuple(min(255, c + brightness) for c in color)
                
                image[y, x] = color
        
        return image

    def julia_fractal(self, max_iter=100, zoom=1.0, c_real=-0.7, c_imag=0.27015, palette='sunset'):
        """Julia set with customizable parameters"""
        image = np.zeros((self.height, self.width, 3), dtype=np.uint8)
        palette = self.palettes[palette]
        c = complex(c_real, c_imag)
        
        for x in range(self.width):
            for y in range(self.height):
                zx = (x - self.width / 2) / (0.5 * zoom * self.width)
                zy = (y - self.height / 2) / (0.5 * zoom * self.height)
                
                z = complex(zx, zy)
                iter_count = 0
                
                while abs(z) < 2 and iter_count < max_iter:
                    z = z * z + c
                    iter_count += 1
                
                if iter_count == max_iter:
                    color = (0, 0, 0)
                else:
                    smooth_iter = iter_count + 1 - math.log(math.log(abs(z))) / math.log(2)
                    color_index = int(smooth_iter * 3) % len(palette)
                    color = palette[color_index]
                    brightness = int((smooth_iter % 1) * 255)
                    color = tuple(min(255, c + brightness) for c in color)
                
                image[y, x] = color
        
        return image

    def cellular_automata(self, rule=30, generations=300, palette='sunset'):
        """Enhanced cellular automata with multiple rules"""
        image = np.zeros((self.height, self.width, 3), dtype=np.uint8)
        palette = self.palettes[palette]
        
        row = [random.randint(0, 1) for _ in range(self.width)]
        
        for gen in range(min(generations, self.height)):
            for x in range(self.width):
                if row[x]:
                    color = palette[gen % len(palette)]
                    image[gen, x] = color
            
            new_row = [0] * self.width
            for x in range(self.width):
                left = row[(x - 1) % self.width]
                center = row[x]
                right = row[(x + 1) % self.width]
                
                pattern = (left << 2) | (center << 1) | right
                new_row[x] = (rule >> pattern) & 1
            
            row = new_row
        
        return image

    def spiral_pattern(self, num_spirals=5, tightness=0.1, palette='sunset'):
        """Enhanced spiral patterns with multiple types"""
        image = np.zeros((self.height, self.width, 3), dtype=np.uint8)
        palette = self.palettes[palette]
        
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
                    color_index = int((angle + radius) * 0.1) % len(palette)
                    color = palette[color_index]
                    alpha = int(255 * (1 - radius / max_radius))
                    color = tuple(min(255, c + alpha // 4) for c in color)
                    image[y, x] = color
        
        return image

    def voronoi_pattern(self, num_points=50, palette='sunset'):
        """Enhanced Voronoi with different distance metrics"""
        image = np.zeros((self.height, self.width, 3), dtype=np.uint8)
        palette = self.palettes[palette]
        
        points = [(random.randint(0, self.width), random.randint(0, self.height)) 
                 for _ in range(num_points)]
        
        for x in range(self.width):
            for y in range(self.height):
                min_dist = float('inf')
                closest_point = 0
                
                for i, (px, py) in enumerate(points):
                    dist = math.sqrt((x - px)**2 + (y - py)**2)
                    if dist < min_dist:
                        min_dist = dist
                        closest_point = i
                
                color_index = closest_point % len(palette)
                color = palette[color_index]
                variation = int(min_dist * 2) % 100
                color = tuple(max(0, min(255, c + variation)) for c in color)
                image[y, x] = color
        
        return image

    def wave_interference(self, frequency1=0.02, frequency2=0.03, amplitude=100, palette='sunset'):
        """Wave interference patterns"""
        image = np.zeros((self.height, self.width, 3), dtype=np.uint8)
        palette = self.palettes[palette]
        
        for x in range(self.width):
            for y in range(self.height):
                wave1 = amplitude * math.sin(x * frequency1) * math.cos(y * frequency1)
                wave2 = amplitude * math.sin(x * frequency2) * math.cos(y * frequency2)
                combined = (wave1 + wave2) / (2 * amplitude)
                
                color_index = int((combined + 1) * (len(palette) - 1) / 2)
                color = palette[color_index]
                image[y, x] = color
        
        return image

    def lissajous_curves(self, a=3, b=2, delta=0, palette='sunset'):
        """Lissajous curve patterns"""
        image = np.zeros((self.height, self.width, 3), dtype=np.uint8)
        palette = self.palettes[palette]
        
        center_x, center_y = self.width // 2, self.height // 2
        scale = min(self.width, self.height) // 4
        
        for t in np.linspace(0, 4 * math.pi, 2000):
            x = int(center_x + scale * math.sin(a * t + delta))
            y = int(center_y + scale * math.sin(b * t))
            
            if 0 <= x < self.width and 0 <= y < self.height:
                color_index = int(t * 2) % len(palette)
                color = palette[color_index]
                image[y, x] = color
        
        return image

    def plasma_clouds(self, scale=0.01, palette='sunset'):
        """Plasma cloud patterns"""
        image = np.zeros((self.height, self.width, 3), dtype=np.uint8)
        palette = self.palettes[palette]
        
        for x in range(self.width):
            for y in range(self.height):
                value = (math.sin(x * scale) + math.sin(y * scale) + 
                        math.sin((x + y) * scale) + math.sin((x - y) * scale)) / 4
                
                color_index = int((value + 1) * (len(palette) - 1) / 2)
                color = palette[color_index]
                image[y, x] = color
        
        return image

    def kaleidoscope(self, num_sections=8, complexity=0.1, palette='sunset'):
        """Kaleidoscope patterns"""
        image = np.zeros((self.height, self.width, 3), dtype=np.uint8)
        palette = self.palettes[palette]
        
        center_x, center_y = self.width // 2, self.height // 2
        
        for x in range(self.width):
            for y in range(self.height):
                dx = x - center_x
                dy = y - center_y
                angle = math.atan2(dy, dx)
                radius = math.sqrt(dx*dx + dy*dy)
                
                # Fold into section
                section_angle = (angle + math.pi) / (2 * math.pi / num_sections)
                folded_angle = (section_angle % 1) * (2 * math.pi / num_sections)
                
                # Create pattern
                pattern_value = math.sin(folded_angle * complexity * radius)
                
                color_index = int((pattern_value + 1) * (len(palette) - 1) / 2)
                color = palette[color_index]
                image[y, x] = color
        
        return image

    def mandala_pattern(self, num_petals=8, radius_scale=0.5, palette='sunset'):
        """Mandala patterns"""
        image = np.zeros((self.height, self.width, 3), dtype=np.uint8)
        palette = self.palettes[palette]
        
        center_x, center_y = self.width // 2, self.height // 2
        max_radius = min(self.width, self.height) // 2
        
        for x in range(self.width):
            for y in range(self.height):
                dx = x - center_x
                dy = y - center_y
                angle = math.atan2(dy, dx)
                radius = math.sqrt(dx*dx + dy*dy)
                
                if radius < max_radius:
                    # Create petal pattern
                    petal_angle = (angle + math.pi) / (2 * math.pi / num_petals)
                    petal_value = math.sin(petal_angle * math.pi)
                    
                    # Add radial variation
                    radial_value = math.sin(radius * radius_scale)
                    
                    combined = (petal_value + radial_value) / 2
                    color_index = int((combined + 1) * (len(palette) - 1) / 2)
                    color = palette[color_index]
                    image[y, x] = color
        
        return image

    def reaction_diffusion(self, iterations=100, feed=0.055, kill=0.062, palette='sunset'):
        """Reaction-diffusion patterns (Gray-Scott model)"""
        image = np.zeros((self.height, self.width, 3), dtype=np.uint8)
        palette = self.palettes[palette]
        
        # Initialize with random values
        u = np.random.random((self.height, self.width))
        v = np.random.random((self.height, self.width))
        
        # Add some initial patterns
        for i in range(10):
            x, y = random.randint(0, self.width-1), random.randint(0, self.height-1)
            u[y-5:y+5, x-5:x+5] = 1.0
            v[y-5:y+5, x-5:x+5] = 1.0
        
        for _ in range(iterations):
            # Laplacian
            u_lap = np.roll(u, 1, axis=0) + np.roll(u, -1, axis=0) + np.roll(u, 1, axis=1) + np.roll(u, -1, axis=1) - 4*u
            v_lap = np.roll(v, 1, axis=0) + np.roll(v, -1, axis=0) + np.roll(v, 1, axis=1) + np.roll(v, -1, axis=1) - 4*v
            
            # Reaction-diffusion equations
            u += 0.1 * (u_lap - u*v*v + feed*(1-u))
            v += 0.1 * (v_lap + u*v*v - (feed+kill)*v)
            
            # Clamp values
            u = np.clip(u, 0, 1)
            v = np.clip(v, 0, 1)
        
        # Convert to image
        for y in range(self.height):
            for x in range(self.width):
                value = u[y, x]
                color_index = int(value * (len(palette) - 1))
                color = palette[color_index]
                image[y, x] = color
        
        return image

    def generate_art(self, algorithm, palette='sunset', **kwargs):
        """Generate art using specified algorithm"""
        kwargs['palette'] = palette
        
        # Clean up parameters - remove empty keys and convert types
        clean_kwargs = {}
        for key, value in kwargs.items():
            if key and key != '' and value is not None:
                # Convert to appropriate type
                if isinstance(value, (int, float)):
                    clean_kwargs[key] = value
                elif isinstance(value, str) and value != '':
                    try:
                        # Try to convert string to number
                        if '.' in value:
                            clean_kwargs[key] = float(value)
                        else:
                            clean_kwargs[key] = int(value)
                    except ValueError:
                        clean_kwargs[key] = value
        
        try:
            if algorithm == 'perlin':
                return self.perlin_noise_art(**clean_kwargs)
            elif algorithm == 'mandelbrot':
                return self.mandelbrot_fractal(**clean_kwargs)
            elif algorithm == 'julia':
                return self.julia_fractal(**clean_kwargs)
            elif algorithm == 'cellular':
                return self.cellular_automata(**clean_kwargs)
            elif algorithm == 'spiral':
                return self.spiral_pattern(**clean_kwargs)
            elif algorithm == 'voronoi':
                return self.voronoi_pattern(**clean_kwargs)
            elif algorithm == 'waves':
                return self.wave_interference(**clean_kwargs)
            elif algorithm == 'lissajous':
                return self.lissajous_curves(**clean_kwargs)
            elif algorithm == 'plasma':
                return self.plasma_clouds(**clean_kwargs)
            elif algorithm == 'kaleidoscope':
                return self.kaleidoscope(**clean_kwargs)
            elif algorithm == 'mandala':
                return self.mandala_pattern(**clean_kwargs)
            elif algorithm == 'reaction_diffusion':
                return self.reaction_diffusion(**clean_kwargs)
            else:
                return self.perlin_noise_art(**clean_kwargs)
        except Exception as e:
            print(f"Error in {algorithm}: {e}")
            print(f"Parameters: {clean_kwargs}")
            raise e

    def image_to_base64(self, image_array):
        """Convert numpy array to base64 string"""
        pil_image = Image.fromarray(image_array)
        buffer = io.BytesIO()
        pil_image.save(buffer, format='PNG')
        img_str = base64.b64encode(buffer.getvalue()).decode()
        return f"data:image/png;base64,{img_str}"

# Global generator instance
generator = AdvancedArtGenerator()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/generate', methods=['POST'])
def generate_art():
    try:
        data = request.json
        algorithm = data.get('algorithm', 'perlin')
        
        # Update generator size if needed
        if 'width' in data and 'height' in data:
            generator.width = data['width']
            generator.height = data['height']
        
        # Generate art
        palette = data.get('palette', 'sunset')
        parameters = data.get('parameters', {})
        image_array = generator.generate_art(algorithm, palette=palette, **parameters)
        
        # Convert to base64
        image_b64 = generator.image_to_base64(image_array)
        
        return jsonify({
            'success': True,
            'image': image_b64,
            'algorithm': algorithm,
            'timestamp': datetime.now().isoformat()
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/palettes')
def get_palettes():
    return jsonify(generator.palettes)

@app.route('/api/algorithms')
def get_algorithms():
    algorithms = {
        'perlin': 'Perlin Noise - Organic patterns',
        'mandelbrot': 'Mandelbrot Fractal - Infinite detail',
        'julia': 'Julia Fractal - Complex plane art',
        'cellular': 'Cellular Automata - Rule-based patterns',
        'spiral': 'Spiral Patterns - Mathematical spirals',
        'voronoi': 'Voronoi Diagrams - Geometric cells',
        'waves': 'Wave Interference - Wave patterns',
        'lissajous': 'Lissajous Curves - Harmonic motion',
        'plasma': 'Plasma Clouds - Colorful plasma',
        'kaleidoscope': 'Kaleidoscope - Symmetric patterns',
        'mandala': 'Mandala - Sacred geometry',
        'reaction_diffusion': 'Reaction-Diffusion - Natural patterns'
    }
    return jsonify(algorithms)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
