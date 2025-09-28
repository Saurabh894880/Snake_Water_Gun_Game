'''

## PROJECT 1: SNAKE, WATER, GUN GAME

We all have played snake, water gun game in our childhood.
If you haven't, google the rules of this game and write a python program** capable of playing this game with the user.

---
'''
# import random

# def playGame(player, computer, pname):
#     player = player.strip().lower()
#     computer = computer.strip().lower()

#     print(f"Computer chose: {computer}")

#     if (player == "snake" and computer == "water") \
#         or (player == "gun" and computer == "snake") \
#         or (player == "water" and computer == "gun"):
#         print(f"{pname} wins the game!")
#     elif player == computer:
#         print("The game is drawn")
#     else:
#         print("Computer wins the game!")

# print("---- Welcome to Snake, Water, Gun Game ----")
# pname = input("Enter your name: ")

# choices = ["snake", "water", "gun"]

# flag = True
# while flag:
#     player_choice = input(f"Enter your choice {pname} [snake / water / gun]: ").lower()

#     if player_choice not in choices:
#         print("❌ Invalid choice! Please choose from snake, water, or gun.")
#         continue

#     computer_choice = random.choice(choices)
#     playGame(player_choice, computer_choice, pname)

#     y = input("Do you want to play again? (y/n): ").strip().lower()
#     if y != 'y':
#         flag = False
#         print("Well Played! The game is over..")


import tkinter as tk
import random
import json
import os
from tkinter import messagebox

try:
    from playsound import playsound
except ImportError:
    playsound = None  # Fallback if playsound is not installed


class SnakeWaterGunGame:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Snake, Water, Gun Game")
        self.root.state('zoomed')  

        # Color scheme
        self.bg_color = "#1a1a2e"
        self.primary_color = "#16213e"
        self.accent_color = "#e94560"
        self.text_color = "#ffffff"
        self.button_color = "#0f3460"
        self.button_hover = "#e94560"

        # Game statistics
        self.player_wins = 0
        self.computer_wins = 0
        self.draws = 0

        # High scores file
        self.highscore_file = "highscore.json"
        self.high_scores = self.load_high_scores()

        # Difficulty (Easy by default)
        self.difficulty = "Easy"

        # Multiplayer toggle
        self.multiplayer = False
        self.turn = 1  # 1 = Player1, 2 = Player2

        self.setup_ui()

    def setup_ui(self):
        self.root.configure(bg=self.bg_color)

        main_frame = tk.Frame(self.root, bg=self.bg_color)
        main_frame.pack(fill="both", expand=True, padx=50, pady=30)

        title_label = tk.Label(
            main_frame,
            text="🐍 SNAKE • WATER • GUN 🔫",
            font=("Arial", 48, "bold"),
            bg=self.bg_color,
            fg=self.accent_color
        )
        title_label.pack(pady=(0, 20))

        # Difficulty + Mode toggle
        control_top = tk.Frame(main_frame, bg=self.bg_color)
        control_top.pack(pady=10)

        tk.Button(control_top, text="🎮 Easy Mode", font=("Arial", 16),
                  bg=self.button_color, fg=self.text_color,
                  cursor="hand2",
                  command=lambda: self.set_difficulty("Easy")).pack(side="left", padx=20)

        tk.Button(control_top, text="🧠 Hard Mode", font=("Arial", 16),
                  bg=self.button_color, fg=self.text_color,
                  cursor="hand2",
                  command=lambda: self.set_difficulty("Hard")).pack(side="left", padx=20)

        tk.Button(control_top, text="👥 Multiplayer", font=("Arial", 16),
                  bg=self.button_color, fg=self.text_color,
                  cursor="hand2",
                  command=self.toggle_multiplayer).pack(side="left", padx=20)

        subtitle_label = tk.Label(
            main_frame,
            text="Choose your weapon wisely!",
            font=("Arial", 24, "italic"),
            bg=self.bg_color,
            fg=self.text_color
        )
        subtitle_label.pack(pady=(10, 30))

        # Buttons frame
        buttons_frame = tk.Frame(main_frame, bg=self.bg_color)
        buttons_frame.pack(pady=30)

        self.create_game_button(buttons_frame, "🐍 SNAKE", "Snake", 0, 0)
        self.create_game_button(buttons_frame, "💧 WATER", "Water", 0, 1)
        self.create_game_button(buttons_frame, "🔫 GUN", "Gun", 0, 2)

        # Results frame
        results_frame = tk.Frame(main_frame, bg=self.primary_color, relief="raised", bd=3)
        results_frame.pack(pady=40, padx=100, fill="x")

        self.player_choice_label = tk.Label(
            results_frame, text="Your Choice: Ready?", font=("Arial", 20, "bold"),
            bg=self.primary_color, fg=self.text_color
        )
        self.player_choice_label.pack(pady=10)

        self.computer_choice_label = tk.Label(
            results_frame, text="Computer/Player 2 Choice: ???", font=("Arial", 20, "bold"),
            bg=self.primary_color, fg=self.text_color
        )
        self.computer_choice_label.pack(pady=10)

        self.result_label = tk.Label(
            results_frame, text="Make your move!", font=("Arial", 32, "bold"),
            bg=self.primary_color, fg="#ffd700"
        )
        self.result_label.pack(pady=20)

        self.explanation_label = tk.Label(
            results_frame, text="", font=("Arial", 16, "italic"),
            bg=self.primary_color, fg="#cccccc", wraplength=800, justify="center"
        )
        self.explanation_label.pack(pady=(0, 20))

        # Score
        self.score_label = tk.Label(
            main_frame, text="SCORE - You: 0 | Opponent: 0 | Draws: 0",
            font=("Arial", 24, "bold"), bg=self.bg_color, fg=self.text_color
        )
        self.score_label.pack(pady=20)

        # High score
        self.high_label = tk.Label(
            main_frame, text=f"🏆 High Score: {self.high_scores.get('high', 0)}",
            font=("Arial", 20, "bold"), bg=self.bg_color, fg="#ffd700"
        )
        self.high_label.pack(pady=10)

        # Reset + Quit
        control_frame = tk.Frame(main_frame, bg=self.bg_color)
        control_frame.pack(pady=20)

        tk.Button(control_frame, text="🔄 RESET", font=("Arial", 18, "bold"),
                  bg=self.button_color, fg=self.text_color,
                  cursor="hand2",
                  command=self.reset_game).pack(side="left", padx=20)

        tk.Button(control_frame, text="❌ QUIT", font=("Arial", 18, "bold"),
                  bg=self.accent_color, fg=self.text_color,
                  cursor="hand2",
                  command=self.root.quit).pack(side="right", padx=20)

    def create_game_button(self, parent, text, choice, row, col):
        btn = tk.Button(parent, text=text, font=("Arial", 24, "bold"),
                        bg=self.button_color, fg=self.text_color,
                        relief="raised", bd=5, padx=40, pady=30, width=12,
                        cursor="hand2",
                        command=lambda: self.play_game(choice))
        btn.grid(row=row, column=col, padx=30, pady=20)

    def set_difficulty(self, level):
        self.difficulty = level
        messagebox.showinfo("Difficulty", f"Difficulty set to {level} Mode 🎮")

    def toggle_multiplayer(self):
        self.multiplayer = not self.multiplayer
        mode = "Multiplayer 👥" if self.multiplayer else "Single Player 🤖"
        messagebox.showinfo("Mode Changed", f"Game mode set to {mode}")
        self.reset_game()  # reset scores & turn
        self.turn = 1

    def play_game(self, choice):
        if self.multiplayer:
            if self.turn == 1:
                self.player1_choice = choice
                self.player_choice_label.config(text=f"Player 1: {choice}")
                self.result_label.config(text="Player 2, make your move!", fg="#ffd700")
                self.turn = 2
            else:
                self.player2_choice = choice
                self.computer_choice_label.config(text=f"Player 2: {choice}")
                self.determine_winner(self.player1_choice, self.player2_choice, multiplayer=True)
                self.turn = 1
        else:
            if self.difficulty == "Easy":
                computer_choice = random.choice(["Snake", "Water", "Gun"])
            else:  # Hard Mode (predicts player tendency)
                computer_choice = self.smart_computer_choice(choice)
            self.determine_winner(choice, computer_choice)

    def smart_computer_choice(self, player_choice):
        """70% chance to counter, 30% random"""
        counters = {"Snake": "Gun", "Water": "Snake", "Gun": "Water"}
        if random.random() < 0.7:
            return counters[player_choice]
        return random.choice(["Snake", "Water", "Gun"])

    def determine_winner(self, player, opponent, multiplayer=False):
        if multiplayer:
            p1, p2 = player, opponent
        else:
            p1, p2 = player, opponent
            self.computer_choice_label.config(text=f"Computer: {p2}")

        # Determine result
        if (p1 == "Snake" and p2 == "Water") or \
           (p1 == "Gun" and p2 == "Snake") or \
           (p1 == "Water" and p2 == "Gun"):
            result = "🎉 YOU WIN! 🎉"
            explanation = f"{p1} beats {p2}"
            self.player_wins += 1
            color = "#00ff00"
            self.play_sound("win.wav")
        elif p1 == p2:
            result = "🤝 DRAW 🤝"
            explanation = f"Both chose {p1}"
            self.draws += 1
            color = "#ffd700"
            self.play_sound("draw.mp3")
        else:
            result = "💻 OPPONENT WINS 💻"
            explanation = f"{p2} beats {p1}"
            self.computer_wins += 1
            color = "#ff6b6b"
            self.play_sound("death.mp3")

        self.result_label.config(text=result, fg=color)
        self.explanation_label.config(text=explanation)
        self.animate_result()

        self.score_label.config(
            text=f"SCORE - You: {self.player_wins} | Opponent: {self.computer_wins} | Draws: {self.draws}"
        )

        if self.player_wins > self.high_scores.get("high", 0):
            self.high_scores["high"] = self.player_wins
            self.save_high_scores()
            self.high_label.config(text=f"🏆 High Score: {self.player_wins}")

    def animate_result(self):
        """Flash result label then reset to proper color"""
        def toggle_color(count=0):
            if count < 6:
                current = self.result_label.cget("fg")
                new_color = self.bg_color if current != self.bg_color else "#ffd700"
                self.result_label.config(fg=new_color)
                self.root.after(200, toggle_color, count + 1)
            else:
                # reset to original color
                self.result_label.config(fg="#ffd700")
        toggle_color()

    def play_sound(self, filename):
        if playsound and os.path.exists(filename):
            try:
                playsound(filename, block=False)
            except:
                pass
        else:
            print(f"Sound file {filename} not found!")

    def reset_game(self):
        self.player_wins = self.computer_wins = self.draws = 0
        self.turn = 1
        self.player_choice_label.config(text="Your Choice: Ready?")
        self.computer_choice_label.config(text="Computer/Player 2 Choice: ???")
        self.result_label.config(text="Make your move!", fg="#ffd700")
        self.explanation_label.config(text="")
        self.score_label.config(text="SCORE - You: 0 | Opponent: 0 | Draws: 0")

    def load_high_scores(self):
        if os.path.exists(self.highscore_file):
            with open(self.highscore_file, "r") as f:
                return json.load(f)
        return {"high": 0}

    def save_high_scores(self):
        with open(self.highscore_file, "w") as f:
            json.dump(self.high_scores, f)

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    game = SnakeWaterGunGame()
    game.run()
