import arcade
import random
import os
import time

# --- Constants ---
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
SCREEN_TITLE = "Asteroids Clone - Tier A (WASD + Player Names + Highscores)"

PLAYER_SPEED = 5
BULLET_SPEED = 10
ASTEROID_SPEED = 2

HIGHSCORE_FILE = "highscores.txt"


class AsteroidGame(arcade.Window):
    def __init__(self):
        super().__init__(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
        self.set_update_rate(1 / 60)
        arcade.set_background_color(arcade.color.BLACK)

        # Game variables
        self.player = None
        self.bullets = None
        self.asteroids = None
        self.score = 0
        self.start_time = None
        self.highscores = self.load_highscores()
        self.game_over = False
        self.name_input_active = False
        self.player_name = ""

    def setup(self):
        """Start or restart the game"""
        self.player = arcade.SpriteCircle(20, arcade.color.WHITE)
        self.player.center_x = SCREEN_WIDTH // 2
        self.player.center_y = SCREEN_HEIGHT // 2

        self.bullets = arcade.SpriteList()
        self.asteroids = arcade.SpriteList()
        self.spawn_asteroids(5)

        self.score = 0
        self.start_time = time.time()
        self.game_over = False
        self.name_input_active = False
        self.player_name = ""

    # ---------------- Highscores ----------------
    def load_highscores(self):
        """Load highscores from file"""
        scores = []
        if os.path.exists(HIGHSCORE_FILE):
            with open(HIGHSCORE_FILE, "r") as f:
                for line in f:
                    parts = line.strip().split(",")
                    if len(parts) == 2:
                        name, score = parts[0].strip(), parts[1].strip()
                        if score.isdigit():
                            scores.append((name, int(score)))
        scores.sort(key=lambda x: x[1], reverse=True)
        return scores

    def save_highscore(self, name, score):
        """Save a new highscore to the file"""
        with open(HIGHSCORE_FILE, "a") as f:
            f.write(f"{name}, {score}\n")
        self.highscores.append((name, score))
        self.highscores.sort(key=lambda x: x[1], reverse=True)

    # ---------------- Asteroids ----------------
    def spawn_asteroids(self, count):
        for _ in range(count):
            asteroid = arcade.SpriteCircle(30, arcade.color.GRAY)
            asteroid.center_x = random.randint(0, SCREEN_WIDTH)
            asteroid.center_y = random.randint(0, SCREEN_HEIGHT)
            asteroid.change_x = random.choice([-ASTEROID_SPEED, ASTEROID_SPEED])
            asteroid.change_y = random.choice([-ASTEROID_SPEED, ASTEROID_SPEED])
            self.asteroids.append(asteroid)

    # ---------------- Drawing ----------------
    def on_draw(self):
        self.clear()

        if self.game_over:
            arcade.draw_text("GAME OVER", 270, 400, arcade.color.RED, 40)
            arcade.draw_text(f"Your Score: {self.score}", 330, 350, arcade.color.WHITE, 20)

            if self.name_input_active:
                arcade.draw_text("Enter your name:", 280, 300, arcade.color.WHITE, 18)
                arcade.draw_text(self.player_name, 320, 270, arcade.color.YELLOW, 20)
                arcade.draw_text("(Press Enter to submit)", 280, 240, arcade.color.GRAY, 14)
            else:
                arcade.draw_text("Press R to Restart", 290, 250, arcade.color.WHITE, 20)

            # Display highscores
            arcade.draw_text("Top 5 Players:", 320, 200, arcade.color.LIGHT_BLUE, 20)
            for i, (name, score) in enumerate(self.highscores[:5]):
                arcade.draw_text(f"{i+1}. {name} - {score}", 320, 170 - i * 25, arcade.color.WHITE, 16)

        else:
            # Draw player, bullets, asteroids
            arcade.draw_circle_filled(self.player.center_x, self.player.center_y, 20, arcade.color.WHITE)
            for bullet in self.bullets:
                arcade.draw_circle_filled(bullet.center_x, bullet.center_y, 5, arcade.color.YELLOW)
            for asteroid in self.asteroids:
                arcade.draw_circle_filled(asteroid.center_x, asteroid.center_y, 30, arcade.color.GRAY)

            # Draw score/time
            elapsed_time = int(time.time() - self.start_time)
            arcade.draw_text(f"Score: {self.score}", 10, 570, arcade.color.WHITE, 16)
            arcade.draw_text(f"Time: {elapsed_time}s", 10, 550, arcade.color.WHITE, 16)

    # ---------------- Game Logic ----------------
    def on_update(self, delta_time):
        if self.game_over or self.name_input_active:
            return

        self.player.update()
        self.bullets.update()
        self.asteroids.update()

        # Move asteroids and wrap around
        for asteroid in self.asteroids:
            asteroid.center_x += asteroid.change_x
            asteroid.center_y += asteroid.change_y
            if asteroid.center_x < 0:
                asteroid.center_x = SCREEN_WIDTH
            elif asteroid.center_x > SCREEN_WIDTH:
                asteroid.center_x = 0
            if asteroid.center_y < 0:
                asteroid.center_y = SCREEN_HEIGHT
            elif asteroid.center_y > SCREEN_HEIGHT:
                asteroid.center_y = 0

        # Bullet hits asteroid
        for bullet in self.bullets:
            hit_list = arcade.check_for_collision_with_list(bullet, self.asteroids)
            if hit_list:
                bullet.remove_from_sprite_lists()
                for asteroid in hit_list:
                    asteroid.remove_from_sprite_lists()
                    self.score += 10

        # Player hits asteroid
        if arcade.check_for_collision_with_list(self.player, self.asteroids):
            self.game_over = True
            self.name_input_active = True

        # Respawn new asteroids if all are gone
        if len(self.asteroids) == 0 and not self.game_over:
            self.spawn_asteroids(5)

        # Remove bullets that go off screen
        for bullet in self.bullets:
            if bullet.center_y > SCREEN_HEIGHT:
                bullet.remove_from_sprite_lists()

    # ---------------- Controls ----------------
    def on_key_press(self, key, modifiers):
        if self.name_input_active:
            # Handle typing name
            if key == arcade.key.BACKSPACE and len(self.player_name) > 0:
                self.player_name = self.player_name[:-1]
            elif key == arcade.key.ENTER:
                name = self.player_name.strip() if self.player_name.strip() else "Player"
                self.save_highscore(name, self.score)
                self.name_input_active = False
            elif 32 <= key <= 126:  # visible characters
                self.player_name += chr(key)
            return

        # Movement keys
        if key == arcade.key.A:
            self.player.change_x = -PLAYER_SPEED
        elif key == arcade.key.D:
            self.player.change_x = PLAYER_SPEED
        elif key == arcade.key.W:
            self.player.change_y = PLAYER_SPEED
        elif key == arcade.key.S:
            self.player.change_y = -PLAYER_SPEED
        elif key == arcade.key.SPACE and not self.game_over:
            bullet = arcade.SpriteCircle(5, arcade.color.YELLOW)
            bullet.center_x = self.player.center_x
            bullet.center_y = self.player.center_y
            bullet.change_y = BULLET_SPEED
            self.bullets.append(bullet)
        elif key == arcade.key.R and not self.name_input_active:
            self.setup()

    def on_key_release(self, key, modifiers):
        if key in (arcade.key.A, arcade.key.D):
            self.player.change_x = 0
        elif key in (arcade.key.W, arcade.key.S):
            self.player.change_y = 0


def main():
    game = AsteroidGame()
    game.setup()
    arcade.run()


if __name__ == "__main__":
    main()
