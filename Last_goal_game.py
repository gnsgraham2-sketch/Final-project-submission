import sys
import random
import pygame
import math
from openai import OpenAI
from Final_project import *

# Initialize Pygame Layout
pygame.init()
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("The Last Goal")
font = pygame.font.SysFont("Arial", 22)
clock = pygame.time.Clock()

# Load background images
bg_intro = pygame.image.load("bro.jpg").convert()
bg_start = pygame.image.load("L.jpg").convert()
bg_stadium = pygame.image.load("L.png").convert()
bg_gameover = pygame.image.load("ages.jpg").convert()
bg_soccer = pygame.image.load('field.jpg').convert()

# Resize images to fit the screen size exactly
bg_intro = pygame.transform.smoothscale(bg_intro, (800, 600))
bg_start = pygame.transform.smoothscale(bg_start, (800, 600))
bg_stadium = pygame.transform.smoothscale(bg_stadium, (800, 600))
bg_gameover = pygame.transform.smoothscale(bg_gameover, (800, 600))
bg_soccer = pygame.transform.smoothscale(bg_soccer, (800, 600))

# --- CHARACTER SELECTION SETUP ---
char_options = [
    pygame.transform.scale(pygame.image.load('(2).png').convert_alpha(), (40, 40)),
    pygame.transform.scale(pygame.image.load('New_Piskel(1).png').convert_alpha(), (40, 40)),
    pygame.transform.scale(pygame.image.load('(3).png').convert_alpha(), (40, 40))
]
char_names = ["New_guy", "OG", "Girl_Power"]

# Stats balancing: Slower players get a faster ball speed!
char_speeds = [3.5, 2.5, 2]     # Player movement speed (Fast -> Slow)
ball_speeds = [4, 7, 10]  # Shot speed (Slow -> Fast)

selected_char_index = 0
player_image = char_options[0]
player_speed = char_speeds[0]
ball_speed = ball_speeds[0]  # Initialize starting shot speed

# Set the initial starting background
current_bg_image = bg_intro

# Load goal, goalie, defender images
goal_image = pygame.image.load('L(1).png').convert_alpha()
goal_image = pygame.transform.scale(goal_image, (20, 300))

goalie_image = pygame.image.load('Zombie.png').convert_alpha()
goalie_image = pygame.transform.scale(goalie_image, (64, 64))

defender_image = pygame.image.load('New.png').convert_alpha()
defender_image = pygame.transform.scale(defender_image, (40, 40))

# OpenAI Initialization API Configuration
OPENAI_API_KEY = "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"


# Core AI Pipeline Functions
def ai_generate_text(prompt):
    try:
        client = OpenAI(api_key=OPENAI_API_KEY)
        response = client.responses.create(
            model="gpt-4o-mini",
            input=prompt
        )
        return response.output_text.strip()
    except Exception:
        return "[AI Offline] The server returned an error."


def ai_flavor(prompt):
    return ai_generate_text(prompt)


def ai_make_puzzle_text(scene):
    return ai_generate_text(
        "Create a short, funny, puzzle for a zombie soccer adventure.\n"
        f"Scene: {scene}\n"
        "Give a soccer themed puzzle to open the trophy vault and three answer choices labeled 1, 2, and 3.\n"
        "Do not include the correct answer.\n"
        "Keep it to 3-6 lines total.\n"
        "Make it include a famous quote by a real soccer player.\n"
        "Do not create or fabricate any fictional characters for the puzzle.\n"
    )


def ai_judge_answer(puzzle_text, player_answer):
    verdict = ai_generate_text(
        "You are judging whether the player's answer solves the puzzle.\n"
        "Be fair and consistent.\n"
        "Reply with one word: CORRECT or WRONG.\n\n"
        f"PUZZLE:\n{puzzle_text}\n\n"
        f"PLAYER ANSWER:\n{player_answer}"
    ).strip().upper()
    return "CORRECT" in verdict


# Game state variables
game_state = "GET_NAME"
current_text = "Enter your player name below and press Enter:"
input_buffer = ""
puzzle_text = ""
buttons = []
user = None
enemy = None
game_over = False

defender_x = 400
defender_y = 300
defender_speed = 1.5
player_x, player_y = 100, 270
ball_x, ball_y = 150, 290
ball_kicked = False
goalie_y = 250
goalie_direction = 1


def wrap_text(text, max_width):
    words = text.replace('\n', ' \n ').split(' ')
    lines = []
    current_line = []
    for word in words:
        if word == '\n':
            lines.append(" ".join(current_line))
            current_line = []
            continue
        test_line = " ".join(current_line + [word])
        if font.size(test_line)[0] < max_width:
            current_line.append(word)
        else:
            lines.append(" ".join(current_line))
            current_line = [word]
    if current_line:
        lines.append(" ".join(current_line))
    return lines


def set_text_screen(text):
    global current_text, buttons
    current_text = text
    buttons = []


def set_choice_screen(text, options):
    global current_text, buttons
    current_text = text
    buttons = []
    y_start = 380
    for i, opt in enumerate(options):
        buttons.append({
            "rect": pygame.Rect(100, y_start + (i * 65), 600, 50),
            "text": opt["text"],
            "action": opt["action"]
        })


# Scene Routing & Decision Logic Trees
def choose_start_yes():
    global current_bg_image
    current_bg_image = bg_start
    set_choice_screen(
        "You begin to enter the stadium as you prepare for the finals of the biggest game of your life.\n\n"
        "Suddenly you hear a public service announcement telling you to leave.",
        [
            {"text": "Option 1: Enter the stadium regardless", "action": choose_enter_stadium},
            {"text": "Option 2: Try to flee the scene", "action": choose_flee}
        ]
    )


def choose_enter_stadium():
    global current_bg_image
    current_bg_image = bg_stadium
    flavor = ai_flavor(
        "Write three sentences about entering a zombie filled stadium with an unnamed dictator watching you.")
    set_choice_screen(
        flavor + "\n\nYou get the last chance in the game to score a goal but some zombies are chasing you.",
        [
            {"text": "1: Score the winning goal and achieve your dreams", "action": choose_score},
            {"text": "2: Run for your life", "action": choose_run_life}
        ]
    )


def choose_flee():
    global current_bg_image
    current_bg_image = bg_gameover
    set_text_screen(
        f"You try to leave the stadium but the dictator {enemy.name} leaves you there and you become infected. Game Over.")


def choose_run_life():
    global current_bg_image
    current_bg_image = bg_gameover
    flavor = ai_flavor("write a family friendly description of how you lost that pertains to the current game")
    set_text_screen(flavor + "\n\nGame Over.")


def choose_score():
    global game_state, current_text, buttons
    # Transition to Character Selection first!
    game_state = "CHARACTER_SELECT"
    current_text = ""
    buttons = []


def start_minigame():
    global game_state, player_x, player_y, ball_x, ball_y, ball_kicked, defender_x, defender_y, current_bg_image
    current_bg_image = bg_soccer
    player_x, player_y = 100, 270
    ball_x, ball_y = 150, 290
    defender_x, defender_y = 400, 300
    ball_kicked = False
    game_state = "SOCCER_MINIGAME"


def puzzle_time():
    global game_state, puzzle_text
    puzzle_text = ai_make_puzzle_text("A locked vault door to the trophy needs a passcode clue hidden in your cleats.")
    flavor = ai_flavor("You won the game go in and collect your trophy\n")
    set_text_screen(flavor + "\n\nGo in to unlock your trophy. Your cleats contain a clue:\n\n" + puzzle_text)
    game_state = "PUZZLE"


def submit_puzzle_answer(ans):
    global game_state
    if ai_judge_answer(puzzle_text, ans):
        set_choice_screen(
            f"Correct! The vault door clicks open.\nBut the dictator {enemy.name} is waiting!",
            [
                {"text": "1: Claim victory!", "action": run_game_loop},
                {"text": "2: Use the power of teamwork and sacrifice teammates",
                 "action": lambda: set_text_screen("You beat the game, but as a coward.")}
            ]
        )
        game_state = "CHOICE_TREE"
    else:
        global current_bg_image
        current_bg_image = bg_gameover
        set_text_screen(f"Wrong! A siren starts wailing and the dictator {enemy.name} catches you. Game Over!")
        game_state = "TEXT_ONLY"


# --- MAIN RUNTIME LOOP ---
while True:
    screen.blit(current_bg_image, (0, 0))

    # --- 1. EVENT PROCESSING ---
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for btn in buttons:
                if btn["rect"].collidepoint(event.pos):
                    btn["action"]()

        elif event.type == pygame.KEYDOWN:
            if game_state == "GET_NAME":
                if event.key == pygame.K_RETURN and input_buffer.strip():
                    user = europe(input_buffer.strip(), random.randint(0, 975), random.randint(0, 46),
                                  random.randint(0, 9), random.randint(1, 6))
                    enemy = SouthA(random.choice(["messi", "pele", "maradona", "neymar"]), random.randint(0, 975),
                                   random.randint(0, 46), random.randint(0, 9), random.randint(1, 6))

                    input_buffer = ""
                    set_choice_screen(f"Welcome {user.name} to the Last Goal. Ready to begin?", [
                        {"text": "Yes", "action": choose_start_yes},
                        {"text": "No", "action": lambda: (pygame.quit(), sys.exit())}
                    ])
                    game_state = "CHOICE_TREE"
                elif event.key == pygame.K_BACKSPACE:
                    input_buffer = input_buffer[:-1]
                else:
                    if event.unicode.isalnum() or event.unicode == ' ':
                        input_buffer += event.unicode

            elif game_state == "CHARACTER_SELECT":
                if event.key == pygame.K_LEFT:
                    selected_char_index = (selected_char_index - 1) % len(char_options)
                elif event.key == pygame.K_RIGHT:
                    selected_char_index = (selected_char_index + 1) % len(char_options)
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    # Set selected character image, player movement speed, and shot speed
                    player_image = char_options[selected_char_index]
                    player_speed = char_speeds[selected_char_index]
                    ball_speed = ball_speeds[selected_char_index]
                    start_minigame()

            elif game_state == "PUZZLE":
                if event.key == pygame.K_RETURN and input_buffer.strip():
                    ans = input_buffer.strip()
                    input_buffer = ""
                    submit_puzzle_answer(ans)
                elif event.key == pygame.K_BACKSPACE:
                    input_buffer = input_buffer[:-1]
                else:
                    input_buffer += event.unicode

            elif game_state == "SOCCER_MINIGAME":
                if event.key == pygame.K_SPACE:
                    ball_kicked = True

    # --- 2. GAME STATE LOGIC ---
    if game_state == "SOCCER_MINIGAME":
        keys = pygame.key.get_pressed()
        if keys[pygame.K_UP] and player_y > 150: player_y -= player_speed
        if keys[pygame.K_DOWN] and player_y < 420: player_y += player_speed
        if keys[pygame.K_LEFT] and player_x > 50: player_x -= player_speed
        if keys[pygame.K_RIGHT] and player_x < 650: player_x += player_speed

        if not ball_kicked:
            ball_x = player_x + 40
            ball_y = player_y + 20
        else:
            ball_x += ball_speed  # Uses chosen character's ball speed!

        # Defender AI logic
        dx = ball_x - defender_x
        dy = ball_y - defender_y
        distance = math.hypot(dx, dy)

        if distance != 0:
            defender_x += (dx / distance) * defender_speed
            defender_y += (dy / distance) * defender_speed

        defender_rect = pygame.Rect(defender_x, defender_y, 40, 40)
        ball_rect = pygame.Rect(ball_x - 12, ball_y - 12, 24, 24)

        if defender_rect.colliderect(ball_rect):
            current_bg_image = bg_gameover
            set_text_screen("TACKLED! The defender stole the ball! Game Over.")
            game_state = "TEXT_ONLY"

        # Goalie logic
        goalie_y += 4 * goalie_direction
        if goalie_y > 380 or goalie_y < 180:
            goalie_direction *= -1

        if ball_x >= 720:
            if goalie_y <= ball_y <= goalie_y + 60:
                current_bg_image = bg_gameover
                set_text_screen("SAVED BY THE ZOMBIE! The goalie blocks your shot! Game Over.")
                game_state = "TEXT_ONLY"
            else:
                puzzle_time()

    # --- 3. RENDERING LAYER ---
    wrapped = wrap_text(current_text, 700)
    for idx, line in enumerate(wrapped):
        txt_surf = font.render(line, True, (240, 240, 240))
        screen.blit(txt_surf, (50, 40 + idx * 30))

    if game_state in ["GET_NAME", "PUZZLE"]:
        input_box = pygame.Rect(100, 450, 600, 45)
        pygame.draw.rect(screen, (45, 45, 55), input_box)
        pygame.draw.rect(screen, (0, 220, 120), input_box, 2)

        val_surf = font.render(input_buffer, True, (255, 255, 255))
        screen.blit(val_surf, (110, 460))

        hint_surf = font.render("Press Enter to submit your text", True, (140, 140, 150))
        screen.blit(hint_surf, (100, 510))

    elif game_state == "CHARACTER_SELECT":
        title_font = pygame.font.SysFont("Arial", 36)
        title = title_font.render("SELECT YOUR PLAYER", True, (255, 255, 255))
        screen.blit(title, (240, 120))

        x_positions = [220, 380, 540]
        for i in range(3):
            x = x_positions[i]
            y = 260

            if i == selected_char_index:
                pygame.draw.rect(screen, (255, 215, 0), (x - 10, y - 10, 60, 60), 3)
            else:
                pygame.draw.rect(screen, (80, 80, 80), (x - 10, y - 10, 60, 60), 1)

            screen.blit(char_options[i], (x, y))

            # Render name and stats
            name_tag = font.render(char_names[i], True, (255, 255, 255))
            screen.blit(name_tag, (x - 5, y + 60))

            speed_tag = font.render(f"Move: {char_speeds[i]}", True, (180, 180, 180))
            screen.blit(speed_tag, (x - 10, y + 85))

            shot_tag = font.render(f"Shot: {ball_speeds[i]}", True, (180, 180, 180))
            screen.blit(shot_tag, (x - 10, y + 110))

        prompt = font.render("Use LEFT/RIGHT arrows, PRESS SPACE to Select", True, (180, 180, 180))
        screen.blit(prompt, (180, 450))

    # Choice Box Button Rendering
    for btn in buttons:
        mx, my = pygame.mouse.get_pos()
        color = (75, 75, 90) if btn["rect"].collidepoint(mx, my) else (55, 55, 70)
        pygame.draw.rect(screen, color, btn["rect"])
        pygame.draw.rect(screen, (180, 180, 200), btn["rect"], 1)

        btn_surf = font.render(btn["text"], True, (255, 255, 255))
        screen.blit(btn_surf, (btn["rect"].x + 20, btn["rect"].y + 12))

    if game_state == "SOCCER_MINIGAME":
        screen.blit(current_bg_image, (0, 0))
        screen.blit(goal_image, (740, 150))
        screen.blit(player_image, (player_x, player_y))
        screen.blit(defender_image, (defender_x, defender_y))
        screen.blit(goalie_image, (680, goalie_y))
        pygame.draw.circle(screen, (255, 255, 255), (int(ball_x), int(ball_y)), 12)

        instructions = font.render("Move with Arrow Keys. Press SPACE to Shoot!", True, (255, 255, 255))
        screen.blit(instructions, (200, 20))

    pygame.display.flip()
    clock.tick(30)