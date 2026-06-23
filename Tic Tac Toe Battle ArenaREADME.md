Tic Tac Toe Battle Arena

Overview

Tic Tac Toe Battle Arena is a modern GUI-based Tic Tac Toe game developed in Python using Tkinter. The game provides an engaging user experience with multiple themes, sound effects, background music, AI opponents with different difficulty levels, player statistics tracking, and a dashboard for viewing match history and performance.

---

Features

Game Modes

- Player vs Computer
- Player vs Player

AI Difficulty Levels

- Easy (Random Moves)
- Medium (Winning and Blocking Strategy)
- Hard (Minimax Algorithm with Alpha-Beta Pruning)

User Interface

- Modern Battle Arena Theme
- Multiple Color Themes:
  - Neon Dark
  - Light
  - Ocean
  - Sunset
- Animated Splash Screen
- Hover Effects
- Win Highlight Animations

Sound System

- Background Music Support
- Sound Effects
- Volume Control
- Music Toggle Option

Statistics & Dashboard

- Player Win/Loss/Draw Records
- Match History
- Win Rate Calculation
- Rank System:
  - Rookie
  - Bronze
  - Silver
  - Gold
  - Diamond
  - Legend

Data Persistence

- Player statistics saved locally using JSON.
- Match history stored automatically.

Keyboard Controls

Use numpad-style controls:

Key| Position
7| Top Left
8| Top Center
9| Top Right
4| Middle Left
5| Center
6| Middle Right
1| Bottom Left
2| Bottom Center
3| Bottom Right

---

Technologies Used

- Python 3.x
- Tkinter
- Pygame
- JSON
- Datetime
- OS Module

---

Project Structure

Project Folder/
│
├── tic_tac_toe.py
├── ttt_data.json
├── free_fire.mp3
└── README.md

---

Installation

1. Clone the Repository

git clone <repository-url>

2. Install Required Libraries

pip install pygame

3. Run the Project

python tic_tac_toe.py

---

How the AI Works

Easy Mode

The computer selects a random available cell.

Medium Mode

The computer:

1. Looks for a winning move.
2. Blocks the opponent's winning move.
3. Otherwise chooses a random move.

Hard Mode

Uses the Minimax Algorithm with Alpha-Beta Pruning to calculate the optimal move and is extremely difficult to defeat.

---

Main Functions

Function| Purpose
play_music()| Plays background music
stop_music()| Stops music
show_splash()| Displays splash screen
show_setup_screen()| Displays game setup page
show_game_screen()| Creates game board
check_winner()| Checks winning condition
make_move()| Handles player move
do_computer_move()| Executes AI move
minimax()| AI decision-making algorithm
save_data()| Saves player data
load_data()| Loads saved player data
show_dashboard()| Displays player statistics

---

Data Storage Format

Player data is stored in:

{
  "Player1": {
    "wins": 5,
    "losses": 2,
    "draws": 1,
    "history": []
  }
}

---

Future Enhancements

- Online Multiplayer
- Login System
- Cloud Save
- Global Leaderboard
- Tournament Mode
- Custom Board Sizes
- AI Learning Capability

---

Limitations

- No online multiplayer support.
- Statistics stored locally only.
- Requires Python and Pygame installation.

---

License

This project is developed for educational and learning purposes.