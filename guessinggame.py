import pygame
import random
import sys
import math

# Initialize Pygame
pygame.init()

# Constants
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 700
BACKGROUND = (15, 15, 35)
NEON_BLUE = (0, 255, 255)
NEON_PINK = (255, 20, 147)
NEON_GREEN = (57, 255, 20)
NEON_PURPLE = (138, 43, 226)
NEON_ORANGE = (255, 165, 0)
NEON_YELLOW = (255, 255, 0)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
DARK_BLUE = (25, 25, 60)
GLOW_BLUE = (100, 149, 237)

# Create the display
screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("🎯 NEON GUESSING GAME 🎯")

# Fonts
title_font = pygame.font.Font(None, 64)
text_font = pygame.font.Font(None, 36)
button_font = pygame.font.Font(None, 32)
small_font = pygame.font.Font(None, 24)


class AnimatedButton:
    def __init__(self, x, y, width, height, text, color, shape="rect"):
        self.rect = pygame.Rect(x, y, width, height)
        self.original_rect = self.rect.copy()
        self.text = text
        self.color = color
        self.shape = shape
        self.is_hovered = False
        self.is_clicked = False
        self.glow_intensity = 0
        self.pulse_offset = random.uniform(0, 2 * math.pi)

    def update(self):
        # Pulsing glow effect
        self.glow_intensity = (math.sin(pygame.time.get_ticks() * 0.005 + self.pulse_offset) + 1) * 30

        # Hover effect
        if self.is_hovered:
            scale = 1.1
            self.rect.width = int(self.original_rect.width * scale)
            self.rect.height = int(self.original_rect.height * scale)
            self.rect.center = self.original_rect.center
        else:
            self.rect = self.original_rect.copy()

    def draw(self, surface):
        # Draw glow effect
        glow_color = tuple(min(255, c + int(self.glow_intensity)) for c in self.color)
        glow_rect = self.rect.inflate(20, 20)

        if self.shape == "circle":
            # Draw glow
            pygame.draw.circle(surface, glow_color, self.rect.center, self.rect.width // 2 + 10)
            # Draw main button
            pygame.draw.circle(surface, self.color, self.rect.center, self.rect.width // 2)
            pygame.draw.circle(surface, WHITE, self.rect.center, self.rect.width // 2, 3)
        elif self.shape == "hexagon":
            # Calculate hexagon points
            center_x, center_y = self.rect.center
            radius = min(self.rect.width, self.rect.height) // 2
            points = []
            for i in range(6):
                angle = math.pi * i / 3
                x = center_x + radius * math.cos(angle)
                y = center_y + radius * math.sin(angle)
                points.append((x, y))

            # Draw glow (larger hexagon)
            glow_points = []
            for i in range(6):
                angle = math.pi * i / 3
                x = center_x + (radius + 10) * math.cos(angle)
                y = center_y + (radius + 10) * math.sin(angle)
                glow_points.append((x, y))
            pygame.draw.polygon(surface, glow_color, glow_points)

            # Draw main hexagon
            pygame.draw.polygon(surface, self.color, points)
            pygame.draw.polygon(surface, WHITE, points, 3)
        elif self.shape == "diamond":
            center_x, center_y = self.rect.center
            w, h = self.rect.width // 2, self.rect.height // 2
            points = [
                (center_x, center_y - h),  # top
                (center_x + w, center_y),  # right
                (center_x, center_y + h),  # bottom
                (center_x - w, center_y)  # left
            ]

            # Draw glow
            glow_points = [
                (center_x, center_y - h - 10),
                (center_x + w + 10, center_y),
                (center_x, center_y + h + 10),
                (center_x - w - 10, center_y)
            ]
            pygame.draw.polygon(surface, glow_color, glow_points)
            pygame.draw.polygon(surface, self.color, points)
            pygame.draw.polygon(surface, WHITE, points, 3)
        else:  # rectangle with rounded corners effect
            # Draw glow
            pygame.draw.rect(surface, glow_color, glow_rect, border_radius=15)
            # Draw main button
            pygame.draw.rect(surface, self.color, self.rect, border_radius=15)
            pygame.draw.rect(surface, WHITE, self.rect, 3, border_radius=15)

        # Draw text with shadow
        shadow_surface = button_font.render(self.text, True, BLACK)
        text_surface = button_font.render(self.text, True, WHITE)

        shadow_rect = shadow_surface.get_rect(center=(self.rect.centerx + 2, self.rect.centery + 2))
        text_rect = text_surface.get_rect(center=self.rect.center)

        surface.blit(shadow_surface, shadow_rect)
        surface.blit(text_surface, text_rect)

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.is_hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                self.is_clicked = True
                return True
        elif event.type == pygame.MOUSEBUTTONUP:
            self.is_clicked = False
        return False


class ParticleEffect:
    def __init__(self):
        self.particles = []

    def add_particle(self, x, y, color):
        for _ in range(10):
            particle = {
                'x': x + random.randint(-10, 10),
                'y': y + random.randint(-10, 10),
                'vx': random.uniform(-2, 2),
                'vy': random.uniform(-3, -1),
                'color': color,
                'life': 60,
                'max_life': 60
            }
            self.particles.append(particle)

    def update(self):
        for particle in self.particles[:]:
            particle['x'] += particle['vx']
            particle['y'] += particle['vy']
            particle['vy'] += 0.1  # gravity
            particle['life'] -= 1

            if particle['life'] <= 0:
                self.particles.remove(particle)

    def draw(self, surface):
        for particle in self.particles:
            alpha = int(255 * (particle['life'] / particle['max_life']))
            color = (*particle['color'], alpha)
            size = max(1, int(3 * (particle['life'] / particle['max_life'])))
            pygame.draw.circle(surface, particle['color'], (int(particle['x']), int(particle['y'])), size)


class GuessingGame:
    def __init__(self):
        self.secret_number = random.randint(1, 100)
        self.guesses_left = 3
        self.game_over = False
        self.won = False
        self.current_guess = ""
        self.message = "🎯 Guess a number between 1 and 100! 🎯"
        self.guess_history = []
        self.particles = ParticleEffect()

        # Create stylized number buttons with different shapes
        self.number_buttons = []
        button_colors = [NEON_BLUE, NEON_PINK, NEON_GREEN, NEON_PURPLE, NEON_ORANGE,
                         NEON_YELLOW, NEON_BLUE, NEON_PINK, NEON_GREEN, NEON_PURPLE]
        button_shapes = ["circle", "hexagon", "diamond", "rect", "circle",
                         "hexagon", "diamond", "rect", "circle", "hexagon"]

        start_x = 100
        start_y = 350

        for i in range(10):
            x = start_x + (i % 5) * 120
            y = start_y + (i // 5) * 100
            button = AnimatedButton(x, y, 80, 80, str(i), button_colors[i], button_shapes[i])
            self.number_buttons.append(button)

        # Special action buttons
        self.submit_button = AnimatedButton(700, 380, 150, 60, "🚀 FIRE!", NEON_GREEN, "diamond")
        self.clear_button = AnimatedButton(700, 460, 150, 60, "💥 CLEAR", NEON_ORANGE, "hexagon")
        self.play_again_button = AnimatedButton(400, 550, 200, 80, "🎮 PLAY AGAIN", NEON_PURPLE, "rect")

    def reset_game(self):
        self.secret_number = random.randint(1, 100)
        self.guesses_left = 3
        self.game_over = False
        self.won = False
        self.current_guess = ""
        self.message = "🎯 Guess a number between 1 and 100! 🎯"
        self.guess_history = []
        self.particles = ParticleEffect()

    def make_guess(self):
        if not self.current_guess or not self.current_guess.isdigit():
            self.message = "⚠️ Please enter a valid number! ⚠️"
            return

        guess = int(self.current_guess)
        if guess < 1 or guess > 100:
            self.message = "⚠️ Number must be between 1 and 100! ⚠️"
            return

        self.guess_history.append(guess)
        self.guesses_left -= 1

        if guess == self.secret_number:
            self.won = True
            self.game_over = True
            self.message = f"🎉 INCREDIBLE! You nailed it! 🎉"
            # Add victory particles
            for _ in range(50):
                self.particles.add_particle(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2, NEON_GREEN)
        elif self.guesses_left == 0:
            self.game_over = True
            self.message = f"💀 GAME OVER! The number was {self.secret_number} 💀"
            # Add defeat particles
            for _ in range(30):
                self.particles.add_particle(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2, NEON_PINK)
        elif guess < self.secret_number:
            self.message = f"🔥 TOO LOW! {self.guesses_left} shots left! 🔥"
        else:
            self.message = f"❄️ TOO HIGH! {self.guesses_left} shots left! ❄️"

        self.current_guess = ""

    def draw_background(self, surface):
        # Animated background
        surface.fill(BACKGROUND)

        # Draw animated grid
        time = pygame.time.get_ticks() * 0.001
        for i in range(0, WINDOW_WIDTH, 50):
            alpha = int(50 + 30 * math.sin(time + i * 0.01))
            color = (*DARK_BLUE, alpha)
            pygame.draw.line(surface, DARK_BLUE, (i, 0), (i, WINDOW_HEIGHT), 1)

        for i in range(0, WINDOW_HEIGHT, 50):
            alpha = int(50 + 30 * math.sin(time + i * 0.01))
            pygame.draw.line(surface, DARK_BLUE, (0, i), (WINDOW_WIDTH, i), 1)

    def draw(self, surface):
        self.draw_background(surface)

        # Update and draw particles
        self.particles.update()
        self.particles.draw(surface)

        # Animated title with glow
        title_glow = title_font.render("🎯 NEON GUESSING GAME 🎯", True, NEON_BLUE)
        title_text = title_font.render("🎯 NEON GUESSING GAME 🎯", True, WHITE)

        glow_rect = title_glow.get_rect(center=(WINDOW_WIDTH // 2 + 2, 52))
        title_rect = title_text.get_rect(center=(WINDOW_WIDTH // 2, 50))

        surface.blit(title_glow, glow_rect)
        surface.blit(title_text, title_rect)

        # Current guess display with neon box
        guess_box = pygame.Rect(100, 150, 400, 60)
        pygame.draw.rect(surface, DARK_BLUE, guess_box, border_radius=10)
        pygame.draw.rect(surface, NEON_BLUE, guess_box, 3, border_radius=10)

        guess_text = text_font.render(f"Your Guess: {self.current_guess or '___'}", True, WHITE)
        guess_rect = guess_text.get_rect(center=guess_box.center)
        surface.blit(guess_text, guess_rect)

        # Guesses left with animated bar
        if not self.game_over:
            bar_width = 300
            bar_height = 20
            bar_x = 100
            bar_y = 250

            # Background bar
            pygame.draw.rect(surface, DARK_BLUE, (bar_x, bar_y, bar_width, bar_height), border_radius=10)

            # Progress bar
            progress = (self.guesses_left / 3) * bar_width
            colors = [NEON_PINK, NEON_ORANGE, NEON_GREEN]
            color = colors[self.guesses_left - 1] if self.guesses_left > 0 else NEON_PINK
            pygame.draw.rect(surface, color, (bar_x, bar_y, progress, bar_height), border_radius=10)

            guesses_text = text_font.render(f"Lives: {self.guesses_left}/3", True, WHITE)
            surface.blit(guesses_text, (bar_x, bar_y - 30))

        # Message with dynamic colors
        if "TOO LOW" in self.message:
            msg_color = NEON_ORANGE
        elif "TOO HIGH" in self.message:
            msg_color = NEON_BLUE
        elif "INCREDIBLE" in self.message:
            msg_color = NEON_GREEN
        elif "GAME OVER" in self.message:
            msg_color = NEON_PINK
        else:
            msg_color = WHITE

        message_text = text_font.render(self.message, True, msg_color)
        message_rect = message_text.get_rect(center=(WINDOW_WIDTH // 2, 300))
        surface.blit(message_text, message_rect)

        # Guess history with fancy display
        if self.guess_history:
            history_y = 580
            history_text = small_font.render("Previous Attempts:", True, WHITE)
            surface.blit(history_text, (100, history_y))

            for i, guess in enumerate(self.guess_history):
                x = 300 + i * 60
                # Draw circle for each guess
                if guess < self.secret_number:
                    color = NEON_ORANGE
                elif guess > self.secret_number:
                    color = NEON_BLUE
                else:
                    color = NEON_GREEN

                pygame.draw.circle(surface, color, (x, history_y + 15), 20)
                pygame.draw.circle(surface, WHITE, (x, history_y + 15), 20, 2)

                guess_surface = small_font.render(str(guess), True, WHITE)
                guess_rect = guess_surface.get_rect(center=(x, history_y + 15))
                surface.blit(guess_surface, guess_rect)

        # Update and draw buttons
        if not self.game_over:
            for button in self.number_buttons:
                button.update()
                button.draw(surface)

            self.submit_button.update()
            self.submit_button.draw(surface)
            self.clear_button.update()
            self.clear_button.draw(surface)

        if self.game_over:
            self.play_again_button.update()
            self.play_again_button.draw(surface)

    def handle_event(self, event):
        if not self.game_over:
            for i, button in enumerate(self.number_buttons):
                if button.handle_event(event):
                    if len(self.current_guess) < 3:
                        self.current_guess += str(i)
                        # Add click particles
                        self.particles.add_particle(button.rect.centerx, button.rect.centery, button.color)

            if self.submit_button.handle_event(event):
                self.make_guess()
                self.particles.add_particle(self.submit_button.rect.centerx, self.submit_button.rect.centery,
                                            NEON_GREEN)

            if self.clear_button.handle_event(event):
                self.current_guess = ""
                self.particles.add_particle(self.clear_button.rect.centerx, self.clear_button.rect.centery, NEON_ORANGE)

        if self.game_over and self.play_again_button.handle_event(event):
            self.reset_game()
            self.particles.add_particle(self.play_again_button.rect.centerx, self.play_again_button.rect.centery,
                                        NEON_PURPLE)

        # Keyboard input
        if event.type == pygame.KEYDOWN and not self.game_over:
            if event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                self.make_guess()
            elif event.key == pygame.K_BACKSPACE:
                self.current_guess = self.current_guess[:-1]
            elif event.unicode.isdigit() and len(self.current_guess) < 3:
                self.current_guess += event.unicode


def main():
    clock = pygame.time.Clock()
    game = GuessingGame()

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            game.handle_event(event)

        game.draw(screen)
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
