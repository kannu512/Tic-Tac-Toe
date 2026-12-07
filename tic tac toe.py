'''import tkinter as tk
from tkinter import messagebox, ttk
import random
from datetime import datetime
import json
import os
import threading

# ─────────────────────────────────────────
# SOUND SYSTEM (pygame optional)
# ─────────────────────────────────────────
SOUND_ENABLED = False
pygame_music  = None

try:
    import pygame
    pygame.mixer.init()
    SOUND_ENABLED = True
except Exception:
    pass

MUSIC_FILES = ["free_fire.mp3"]
current_track_index = 0
music_on   = True
sfx_on     = True
volume_val = 0.5

def play_music():
    global current_track_index
    if not SOUND_ENABLED or not music_on:
        return
    path = MUSIC_FILES[current_track_index % len(MUSIC_FILES)]
    try:
        pygame.mixer.music.load(path)
        pygame.mixer.music.set_volume(volume_val)
        pygame.mixer.music.play(-1)
    except Exception as e:
        print(f"Music error: {e}")
        pass

def stop_music():
    if SOUND_ENABLED:
        try:
            pygame.mixer.music.stop()
        except Exception:
            pass

def toggle_music():
    global music_on
    music_on = not music_on
    if music_on:
        play_music()
    else:
        stop_music()

def set_volume(val):
    global volume_val
    volume_val = float(val)
    if SOUND_ENABLED:
        try:
            pygame.mixer.music.set_volume(volume_val)
        except Exception:
            pass

def play_sfx_click():
    if not SOUND_ENABLED or not sfx_on:
        return
    try:
        buf = pygame.mixer.Sound(buffer=bytes([
            128 + int(64 * __import__('math').sin(i * 0.5)) for i in range(2000)
        ]))
        buf.set_volume(volume_val * 0.4)
        buf.play()
    except Exception:
        pass

def play_sfx_win():
    if not SOUND_ENABLED or not sfx_on:
        return
    try:
        data = []
        for i in range(8000):
            freq = 440 + (i / 8000) * 440
            data.append(128 + int(60 * __import__('math').sin(i * freq / 4000)))
        buf = pygame.mixer.Sound(buffer=bytes(data))
        buf.set_volume(volume_val * 0.5)
        buf.play()
    except Exception:
        pass

# ─────────────────────────────────────────
# THEMES
# ─────────────────────────────────────────
THEMES = {
    "Neon Dark": {
        "BG": "#0f0f1a", "CARD": "#16162a", "ACC": "#00d4ff",
        "RED": "#ff4466", "GRN": "#00ff99", "YLW": "#ffaa00",
        "DIM": "#555577", "MID": "#7777aa", "TEXT": "#ffffff",
        "BTN": "#1e1e3a", "BTN_HOV": "#2a2a50", "TOPBAR": "#0a0a14"
    },
    "Light": {
        "BG": "#f0f4f8", "CARD": "#ffffff", "ACC": "#2563eb",
        "RED": "#dc2626", "GRN": "#16a34a", "YLW": "#d97706",
        "DIM": "#94a3b8", "MID": "#64748b", "TEXT": "#1e293b",
        "BTN": "#e2e8f0", "BTN_HOV": "#cbd5e1", "TOPBAR": "#1e293b"
    },
    "Ocean": {
        "BG": "#0a192f", "CARD": "#112240", "ACC": "#64ffda",
        "RED": "#ff6b9d", "GRN": "#64ffda", "YLW": "#ffd700",
        "DIM": "#4a6fa5", "MID": "#8892b0", "TEXT": "#ccd6f6",
        "BTN": "#1d3461", "BTN_HOV": "#233f75", "TOPBAR": "#060e1f"
    },
    "Sunset": {
        "BG": "#1a0a2e", "CARD": "#2d1b4e", "ACC": "#ff6b35",
        "RED": "#ff3864", "GRN": "#36d399", "YLW": "#fbbd23",
        "DIM": "#7c5cbf", "MID": "#a78bda", "TEXT": "#f4d9ff",
        "BTN": "#3d2a6e", "BTN_HOV": "#4e3a85", "TOPBAR": "#120820"
    },
}

current_theme_name = "Neon Dark"
T = THEMES[current_theme_name]

def apply_theme(name):
    global T, current_theme_name
    current_theme_name = name
    T = THEMES[name]

# ─────────────────────────────────────────
# DATA PERSISTENCE
# ─────────────────────────────────────────
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ttt_data.json")

def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r") as f:
                return json.load(f)
        except Exception:
            pass
    return {}

def save_data(data):
    try:
        with open(DATA_FILE, "w") as f:
            json.dump(data, f, indent=2)
    except Exception:
        pass

all_data = load_data()

def get_player_data(name):
    if name not in all_data:
        all_data[name] = {"wins": 0, "losses": 0, "draws": 0, "history": []}
    return all_data[name]

def record_result(p1, p2, winner_name):
    for name in [p1, p2]:
        pd = get_player_data(name)
        if winner_name == "Draw":
            pd["draws"] += 1
        elif winner_name == name:
            pd["wins"] += 1
        else:
            pd["losses"] += 1
        pd["history"].append({
            "vs": p2 if name == p1 else p1,
            "result": "Win" if winner_name == name else ("Draw" if winner_name == "Draw" else "Loss"),
            "time": datetime.now().strftime("%d %b %H:%M"),
        })
        if len(pd["history"]) > 30:
            pd["history"] = pd["history"][-30:]
    save_data(all_data)

# ─────────────────────────────────────────
# GLOBAL GAME STATE
# ─────────────────────────────────────────
board          = [""] * 9
buttons        = []
game_history   = []

player1_name   = "Player 1"
player2_name   = "Player 2"
game_mode      = "computer"
difficulty     = "easy"
current_turn   = "X"
score          = {"X": 0, "O": 0, "Draw": 0}

winning_combinations = [
    [0,1,2],[3,4,5],[6,7,8],
    [0,3,6],[1,4,7],[2,5,8],
    [0,4,8],[2,4,6]
]
NUMPAD_MAP = {"7":0,"8":1,"9":2,"4":3,"5":4,"6":5,"1":6,"2":7,"3":8}

status_label = None
score_x_lbl = score_o_lbl = score_d_lbl = None
wr_canvas = wr_labels_frame = None
history_inner = stats_frame = None

# ─────────────────────────────────────────
# ROOT WINDOW
# ─────────────────────────────────────────
root = tk.Tk()
root.title("Tic Tac Toe  ✦  Battle Arena")
root.geometry("980x660")
root.minsize(800, 580)
root.resizable(True, True)
root.configure(bg=T["BG"])

# ─────────────────────────────────────────
# ANIMATION HELPERS
# ─────────────────────────────────────────
def fade_in_widget(widget, steps=12, delay=18):
    """Simulate fade by packing after delay"""
    pass  # tkinter doesn't support true alpha; we use slide instead

def animate_splash_text(label, texts, idx=0, repeat=True):
    """Cycle through subtitle texts"""
    if not label.winfo_exists():
        return
    label.config(text=texts[idx % len(texts)])
    root.after(2000, lambda: animate_splash_text(label, texts, idx+1, repeat))

def pulse_widget(widget, color1, color2, steps=8, current=0):
    """Pulse color effect on a widget"""
    if not widget.winfo_exists():
        return
    ratio = abs((current % (steps*2)) - steps) / steps
    r1,g1,b1 = root.winfo_rgb(color1)
    r2,g2,b2 = root.winfo_rgb(color2)
    r = int(r1 + (r2-r1)*ratio) >> 8
    g = int(g1 + (g2-g1)*ratio) >> 8
    b = int(b1 + (b2-b1)*ratio) >> 8
    col = f"#{r:02x}{g:02x}{b:02x}"
    try:
        widget.config(fg=col)
    except Exception:
        return
    root.after(80, lambda: pulse_widget(widget, color1, color2, steps, current+1))

def slide_in_frame(frame, direction="left", steps=10, current=0):
    """Slide frame in from a direction"""
    if not frame.winfo_exists() or current > steps:
        return
    ratio = current / steps
    ease  = ratio * (2 - ratio)  # ease-out quad
    try:
        if direction == "down":
            frame.place_configure(rely=0.5 - 0.3*(1-ease) + 0.0, anchor="center")
        root.after(16, lambda: slide_in_frame(frame, direction, steps, current+1))
    except Exception:
        pass

def flash_winning_cells(combo, count=6, on=True):
    """Flash the winning cells"""
    if count <= 0:
        for i in combo:
            buttons[i].config(bg=T["GRN"], fg=T["BG"])
        return
    color = T["GRN"] if on else T["BTN"]
    for i in combo:
        if i < len(buttons) and buttons[i].winfo_exists():
            buttons[i].config(bg=color)
    root.after(180, lambda: flash_winning_cells(combo, count-1, not on))

# ─────────────────────────────────────────
# CLEAR WINDOW
# ─────────────────────────────────────────
def clear_window():
    for w in root.winfo_children():
        w.destroy()
    root.configure(bg=T["BG"])

# ══════════════════════════════════════════
#  SPLASH SCREEN
# ══════════════════════════════════════════
def show_splash():
    clear_window()
    root.unbind("<Key>")

    canvas = tk.Canvas(root, bg=T["BG"], highlightthickness=0)
    canvas.pack(fill="both", expand=True)

    def draw_grid_bg():
        canvas.delete("grid")
        w = canvas.winfo_width() or 980
        h = canvas.winfo_height() or 660
        for x in range(0, w, 60):
            canvas.create_line(x, 0, x, h, fill=T["BTN"], width=1, tags="grid")
        for y in range(0, h, 60):
            canvas.create_line(0, y, w, y, fill=T["BTN"], width=1, tags="grid")

    canvas.after(50, draw_grid_bg)
    canvas.bind("<Configure>", lambda e: draw_grid_bg())

    # Center content
    frame = tk.Frame(canvas, bg=T["BG"])
    canvas.create_window(490, 330, window=frame, anchor="center")

    # Giant title with tic-tac-toe grid icon
    icon_frame = tk.Frame(frame, bg=T["BG"])
    icon_frame.pack(pady=(0, 10))
    grid_chars = ["X","O","X","O","X","O","X","O","X"]
    colors_ic  = [T["ACC"],T["RED"],T["ACC"],T["RED"],T["ACC"],T["RED"],T["ACC"],T["RED"],T["ACC"]]
    for idx, (ch, col) in enumerate(zip(grid_chars, colors_ic)):
        lbl = tk.Label(icon_frame, text=ch, font=("Consolas",22,"bold"),
                       bg=T["BTN"], fg=col, width=2, height=1,
                       relief="flat")
        lbl.grid(row=idx//3, column=idx%3, padx=3, pady=3)

    tk.Label(frame, text="TIC  TAC  TOE",
             font=("Consolas", 46, "bold"), bg=T["BG"], fg=T["TEXT"]).pack(pady=(14,4))
    tk.Label(frame, text="B A T T L E   A R E N A",
             font=("Consolas", 13), bg=T["BG"], fg=T["ACC"]).pack(pady=(0,4))

    sub = tk.Label(frame, text="The ultimate showdown awaits...",
                   font=("Consolas", 11, "italic"), bg=T["BG"], fg=T["DIM"])
    sub.pack(pady=(0, 30))
    animate_splash_text(sub, [
        "The ultimate showdown awaits...",
        "Who will claim victory? ⚔",
        "Strategy. Wit. Domination. 🎯",
        "Press START to enter the arena 🔥",
    ])

    # Glowing start button
    def on_enter(e): btn.config(bg=T["ACC"], fg=T["BG"])
    def on_leave(e): btn.config(bg=T["BTN"], fg=T["ACC"])

    btn = tk.Button(frame, text="  ▶   ENTER THE ARENA  ",
                    font=("Consolas", 15, "bold"),
                    bg=T["BTN"], fg=T["ACC"],
                    activebackground=T["ACC"], activeforeground=T["BG"],
                    relief="flat", bd=0, padx=30, pady=14,
                    cursor="hand2", command=show_setup_screen)
    btn.pack(pady=(0, 18))
    btn.bind("<Enter>", on_enter)
    btn.bind("<Leave>", on_leave)
    pulse_widget(btn, T["ACC"], T["MID"])

    tk.Label(frame, text="v2.0  ✦  Battle Edition",
             font=("Consolas", 9), bg=T["BG"], fg=T["DIM"]).pack()

    play_music()


# ══════════════════════════════════════════
#  SCREEN 1 – SETUP
# ══════════════════════════════════════════
def show_setup_screen():
    global selected_mode, selected_diff
    clear_window()
    buttons.clear()
    board[:] = [""] * 9
    root.unbind("<Key>")

    # Top bar
    topbar = tk.Frame(root, bg=T["TOPBAR"], pady=10)
    topbar.pack(fill="x", side="top")
    tk.Label(topbar, text="⚔  BATTLE ARENA", font=("Consolas",15,"bold"),
             bg=T["TOPBAR"], fg=T["TEXT"]).pack(side="left", padx=16)

    nav_right = tk.Frame(topbar, bg=T["TOPBAR"])
    nav_right.pack(side="right", padx=12)
    mk_topbtn(nav_right, "📊 Dashboard", show_dashboard_select).pack(side="left", padx=4)
    mk_topbtn(nav_right, "⚙ Settings",  show_settings).pack(side="left", padx=4)
    mk_topbtn(nav_right, "🏠 Splash",   show_splash).pack(side="left", padx=4)

    # Main content
    outer = tk.Frame(root, bg=T["BG"])
    outer.place(relx=0.5, rely=0.52, anchor="center")

    tk.Label(outer, text="GAME SETUP",
             font=("Consolas",28,"bold"), bg=T["BG"], fg=T["TEXT"]).pack(pady=(0,4))
    tk.Label(outer, text="Configure your match",
             font=("Consolas",12), bg=T["BG"], fg=T["DIM"]).pack(pady=(0,22))

    card = tk.Frame(outer, bg=T["CARD"], padx=44, pady=32)
    card.pack()

    # Player 1
    lbl_styled(card, "Player 1  (X)", T["ACC"]).grid(row=0, column=0, sticky="w", pady=(0,4))
    p1_entry = styled_entry(card, "Player 1")
    p1_entry.grid(row=1, column=0, sticky="ew", ipady=8, pady=(0,20))

    # Mode
    lbl_styled(card, "Game Mode", T["ACC"]).grid(row=2, column=0, sticky="w", pady=(0,6))
    mode_frame = tk.Frame(card, bg=T["CARD"])
    mode_frame.grid(row=3, column=0, sticky="w")
    selected_mode = tk.StringVar(value="computer")

    mode_btns = []
    def make_mode_btn(text, value):
        def sel():
            selected_mode.set(value)
            for b in mode_btns: b.config(bg=T["BTN"], fg=T["MID"])
            btn.config(bg=T["ACC"], fg=T["BG"])
            if value == "computer":
                diff_frame.grid(); p2_frame.grid_remove()
            else:
                diff_frame.grid_remove(); p2_frame.grid()
        btn = tk.Button(mode_frame, text=text, font=("Consolas",11,"bold"),
                        bg=T["BTN"], fg=T["MID"], relief="flat", bd=0,
                        padx=18, pady=10, cursor="hand2", command=sel)
        return btn

    b1 = make_mode_btn("🤖  vs Computer", "computer")
    b2 = make_mode_btn("👥  2 Players",   "2player")
    b1.pack(side="left", padx=(0,8)); b2.pack(side="left")
    mode_btns.extend([b1,b2])
    b1.config(bg=T["ACC"], fg=T["BG"])

    # Player 2
    p2_frame = tk.Frame(card, bg=T["CARD"])
    p2_frame.grid(row=4, column=0, sticky="ew", pady=(16,0))
    p2_frame.grid_remove()
    lbl_styled(p2_frame, "Player 2  (O)", T["RED"]).pack(anchor="w", pady=(0,4))
    p2_entry = styled_entry(p2_frame, "Player 2")
    p2_entry.pack(fill="x", ipady=8)

    # Difficulty
    diff_frame = tk.Frame(card, bg=T["CARD"])
    diff_frame.grid(row=4, column=0, sticky="ew", pady=(16,0))
    lbl_styled(diff_frame, "Difficulty", T["ACC"]).pack(anchor="w", pady=(0,6))
    df2 = tk.Frame(diff_frame, bg=T["CARD"]); df2.pack(anchor="w")
    selected_diff = tk.StringVar(value="easy")
    diff_btns = []
    DCOL = {"easy":T["GRN"], "medium":T["YLW"], "hard":T["RED"]}
    def make_diff_btn(text, value):
        def sel():
            selected_diff.set(value)
            for db in diff_btns: db.config(bg=T["BTN"], fg=T["MID"])
            btn.config(bg=DCOL[value], fg=T["BG"])
        btn = tk.Button(df2, text=text, font=("Consolas",10,"bold"),
                        bg=T["BTN"], fg=T["MID"], relief="flat", bd=0,
                        padx=14, pady=8, cursor="hand2", command=sel)
        return btn
    for t,v in [("🟢 Easy","easy"),("🟡 Medium","medium"),("🔴 Hard","hard")]:
        b = make_diff_btn(t,v); b.pack(side="left", padx=(0,6)); diff_btns.append(b)
    diff_btns[0].config(bg=T["GRN"], fg=T["BG"])

    def start_game():
        global player1_name, player2_name, game_mode, difficulty
        player1_name = p1_entry.get().strip() or "Player 1"
        game_mode    = selected_mode.get()
        difficulty   = selected_diff.get()
        player2_name = (p2_entry.get().strip() or "Player 2") if game_mode=="2player" else "Computer"
        show_game_screen()

    start_btn = tk.Button(card, text="  ⚔   START BATTLE  ",
                          font=("Consolas",13,"bold"),
                          bg=T["ACC"], fg=T["BG"],
                          activebackground=T["MID"], activeforeground=T["BG"],
                          relief="flat", bd=0, padx=30, pady=13,
                          cursor="hand2", command=start_game)
    start_btn.grid(row=5, column=0, pady=(28,0))
    start_btn.bind("<Enter>", lambda e: start_btn.config(bg=T["GRN"]))
    start_btn.bind("<Leave>", lambda e: start_btn.config(bg=T["ACC"]))


# ══════════════════════════════════════════
#  SETTINGS SCREEN
# ══════════════════════════════════════════
def show_settings():
    clear_window()
    root.unbind("<Key>")

    topbar = tk.Frame(root, bg=T["TOPBAR"], pady=10)
    topbar.pack(fill="x")
    mk_topbtn(topbar, "← Back", show_setup_screen).pack(side="left", padx=12)
    tk.Label(topbar, text="⚙  SETTINGS", font=("Consolas",15,"bold"),
             bg=T["TOPBAR"], fg=T["TEXT"]).pack(side="left", padx=8)

    outer = tk.Frame(root, bg=T["BG"])
    outer.place(relx=0.5, rely=0.52, anchor="center")

    card = tk.Frame(outer, bg=T["CARD"], padx=48, pady=36)
    card.pack()

    # ── Theme ──
    lbl_styled(card, "🎨  Theme", T["ACC"]).pack(anchor="w", pady=(0,8))
    tf = tk.Frame(card, bg=T["CARD"]); tf.pack(anchor="w", pady=(0,20))
    tbtns = []
    def sel_theme(name, btn):
        apply_theme(name)
        show_settings()

    for tname in THEMES:
        col = THEMES[tname]["ACC"]
        b = tk.Button(tf, text=tname, font=("Consolas",10,"bold"),
                      bg=T["BTN"] if tname!=current_theme_name else T["ACC"],
                      fg=T["BG"] if tname==current_theme_name else T["MID"],
                      relief="flat", bd=0, padx=14, pady=8, cursor="hand2")
        b.config(command=lambda n=tname, btn=b: sel_theme(n, btn))
        b.pack(side="left", padx=(0,8))

    tk.Frame(card, bg=T["DIM"], height=1).pack(fill="x", pady=(0,18))

    # ── Sound ──
    lbl_styled(card, "🎵  Music", T["ACC"]).pack(anchor="w", pady=(0,8))
    sf = tk.Frame(card, bg=T["CARD"]); sf.pack(anchor="w", pady=(0,6))

    music_var = tk.BooleanVar(value=music_on)
    sfx_var   = tk.BooleanVar(value=sfx_on)

    def toggle_mus():
        global music_on
        music_on = music_var.get()
        if music_on: play_music()
        else: stop_music()

    def toggle_sfx():
        global sfx_on
        sfx_on = sfx_var.get()

    styled_check(sf, "Background Music", music_var, toggle_mus).pack(side="left", padx=(0,20))
    styled_check(sf, "Sound Effects",    sfx_var,   toggle_sfx).pack(side="left")

    tk.Label(card, text="Volume", font=("Consolas",10,"bold"),
             bg=T["CARD"], fg=T["MID"]).pack(anchor="w", pady=(12,4))
    vol_slider = tk.Scale(card, from_=0, to=100, orient="horizontal",
                          command=lambda v: set_volume(int(v)/100),
                          bg=T["CARD"], fg=T["TEXT"], highlightthickness=0,
                          troughcolor=T["BTN"], activebackground=T["ACC"],
                          sliderrelief="flat", length=260)
    vol_slider.set(int(volume_val*100))
    vol_slider.pack(anchor="w", pady=(0,20))

    tk.Frame(card, bg=T["DIM"], height=1).pack(fill="x", pady=(0,18))

    # ── Keyboard hints ──
    lbl_styled(card, "⌨  Keyboard Controls", T["ACC"]).pack(anchor="w", pady=(0,8))
    hints = tk.Frame(card, bg=T["BTN"], padx=16, pady=12)
    hints.pack(anchor="w")
    for line in ["7  8  9    →  Top row",
                 "4  5  6    →  Middle row",
                 "1  2  3    →  Bottom row"]:
        tk.Label(hints, text=line, font=("Consolas",11),
                 bg=T["BTN"], fg=T["TEXT"]).pack(anchor="w", pady=1)


# ══════════════════════════════════════════
#  DASHBOARD – PLAYER SELECT
# ══════════════════════════════════════════
def show_dashboard_select():
    clear_window()
    root.unbind("<Key>")

    topbar = tk.Frame(root, bg=T["TOPBAR"], pady=10)
    topbar.pack(fill="x")
    mk_topbtn(topbar, "← Back", show_setup_screen).pack(side="left", padx=12)
    tk.Label(topbar, text="📊  PLAYER DASHBOARD", font=("Consolas",15,"bold"),
             bg=T["TOPBAR"], fg=T["TEXT"]).pack(side="left", padx=8)

    outer = tk.Frame(root, bg=T["BG"])
    outer.place(relx=0.5, rely=0.5, anchor="center")

    tk.Label(outer, text="Select a Player to View Stats",
             font=("Consolas",16,"bold"), bg=T["BG"], fg=T["TEXT"]).pack(pady=(0,6))
    tk.Label(outer, text="All-time stats saved locally on your device",
             font=("Consolas",10), bg=T["BG"], fg=T["DIM"]).pack(pady=(0,22))

    card = tk.Frame(outer, bg=T["CARD"], padx=40, pady=30)
    card.pack()

    if not all_data:
        tk.Label(card, text="No player data yet.\nPlay some games first! 🎮",
                 font=("Consolas",13), bg=T["CARD"], fg=T["DIM"],
                 justify="center").pack(pady=20)
    else:
        tk.Label(card, text="Known Players:", font=("Consolas",11,"bold"),
                 bg=T["CARD"], fg=T["MID"]).pack(anchor="w", pady=(0,10))
        for pname in all_data:
            pd = all_data[pname]
            total = pd["wins"] + pd["losses"] + pd["draws"]
            wr    = f"{int(pd['wins']/total*100)}% WR" if total else "0 games"
            row   = tk.Frame(card, bg=T["BTN"], padx=16, pady=10)
            row.pack(fill="x", pady=3)
            tk.Label(row, text=f"👤  {pname}", font=("Consolas",12,"bold"),
                     bg=T["BTN"], fg=T["TEXT"]).pack(side="left")
            tk.Label(row, text=f"{total} games  ·  {wr}",
                     font=("Consolas",10), bg=T["BTN"], fg=T["DIM"]).pack(side="left", padx=14)
            n = pname
            btn = tk.Button(row, text="View →", font=("Consolas",10,"bold"),
                            bg=T["ACC"], fg=T["BG"], relief="flat", bd=0,
                            padx=10, pady=4, cursor="hand2",
                            command=lambda name=n: show_dashboard(name))
            btn.pack(side="right")

    lbl_styled(card, "Or enter a name:", T["DIM"]).pack(anchor="w", pady=(16,4))
    ef = tk.Frame(card, bg=T["CARD"]); ef.pack(fill="x")
    entry = styled_entry(ef, "Player name...")
    entry.pack(side="left", fill="x", expand=True, ipady=7)
    tk.Button(ef, text="Go", font=("Consolas",11,"bold"),
              bg=T["ACC"], fg=T["BG"], relief="flat", bd=0,
              padx=14, pady=4, cursor="hand2",
              command=lambda: show_dashboard(entry.get().strip() or "Unknown")).pack(side="left", padx=(8,0))


# ══════════════════════════════════════════
#  DASHBOARD – PLAYER STATS
# ══════════════════════════════════════════
def show_dashboard(name):
    clear_window()
    root.unbind("<Key>")

    topbar = tk.Frame(root, bg=T["TOPBAR"], pady=10)
    topbar.pack(fill="x")
    mk_topbtn(topbar, "← Back", show_dashboard_select).pack(side="left", padx=12)
    tk.Label(topbar, text=f"📊  {name}'s Dashboard", font=("Consolas",14,"bold"),
             bg=T["TOPBAR"], fg=T["TEXT"]).pack(side="left", padx=8)
    mk_topbtn(topbar, "⚙ Settings", show_settings).pack(side="right", padx=12)

    pd = get_player_data(name)
    total  = pd["wins"] + pd["losses"] + pd["draws"]

    main = tk.Frame(root, bg=T["BG"])
    main.pack(fill="both", expand=True, padx=24, pady=20)
    main.columnconfigure(0, weight=1)
    main.columnconfigure(1, weight=1)
    main.rowconfigure(1, weight=1)

    # ── Profile header ──
    header = tk.Frame(main, bg=T["CARD"], padx=24, pady=18)
    header.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0,16))

    tk.Label(header, text="👤", font=("Arial",36),
             bg=T["CARD"]).pack(side="left", padx=(0,16))
    info = tk.Frame(header, bg=T["CARD"]); info.pack(side="left")
    tk.Label(info, text=name, font=("Consolas",22,"bold"),
             bg=T["CARD"], fg=T["TEXT"]).pack(anchor="w")
    rank = get_rank(pd["wins"], total)
    tk.Label(info, text=rank, font=("Consolas",12),
             bg=T["CARD"], fg=T["YLW"]).pack(anchor="w")
    tk.Label(info, text=f"Total games played: {total}",
             font=("Consolas",10), bg=T["CARD"], fg=T["DIM"]).pack(anchor="w")

    # Win rate ring (canvas)
    ring_cv = tk.Canvas(header, width=90, height=90, bg=T["CARD"],
                        highlightthickness=0)
    ring_cv.pack(side="right", padx=10)
    draw_ring(ring_cv, pd["wins"], pd["draws"], pd["losses"], total)

    # ── Stats boxes ──
    stats_row = tk.Frame(main, bg=T["BG"])
    stats_row.grid(row=1, column=0, sticky="nsew", padx=(0,12))

    for label, val, col in [
        ("🏆  Wins",   pd["wins"],   T["GRN"]),
        ("💀  Losses", pd["losses"], T["RED"]),
        ("🤝  Draws",  pd["draws"],  T["YLW"]),
    ]:
        f = tk.Frame(stats_row, bg=T["CARD"], padx=20, pady=18)
        f.pack(fill="x", pady=5)
        tk.Label(f, text=label, font=("Consolas",11,"bold"),
                 bg=T["CARD"], fg=T["MID"]).pack(anchor="w")
        tk.Label(f, text=str(val), font=("Consolas",32,"bold"),
                 bg=T["CARD"], fg=col).pack(anchor="w")

    wr_pct = int(pd["wins"]/total*100) if total else 0
    f2 = tk.Frame(stats_row, bg=T["CARD"], padx=20, pady=18)
    f2.pack(fill="x", pady=5)
    tk.Label(f2, text="📈  Win Rate", font=("Consolas",11,"bold"),
             bg=T["CARD"], fg=T["MID"]).pack(anchor="w")
    tk.Label(f2, text=f"{wr_pct}%", font=("Consolas",32,"bold"),
             bg=T["CARD"], fg=T["ACC"]).pack(anchor="w")

    # ── History ──
    hist_frame = tk.Frame(main, bg=T["CARD"], padx=20, pady=16)
    hist_frame.grid(row=1, column=1, sticky="nsew")
    tk.Label(hist_frame, text="RECENT MATCHES", font=("Consolas",11,"bold"),
             bg=T["CARD"], fg=T["DIM"]).pack(anchor="w", pady=(0,10))

    if not pd["history"]:
        tk.Label(hist_frame, text="No matches yet",
                 font=("Consolas",11), bg=T["CARD"], fg=T["DIM"]).pack()
    else:
        for h in reversed(pd["history"][-12:]):
            row = tk.Frame(hist_frame, bg=T["BTN"], padx=10, pady=6)
            row.pack(fill="x", pady=2)
            rcol = {"Win":T["GRN"],"Loss":T["RED"],"Draw":T["YLW"]}[h["result"]]
            icon = {"Win":"🏆","Loss":"💀","Draw":"🤝"}[h["result"]]
            tk.Label(row, text=f"{icon} {h['result']}", font=("Consolas",10,"bold"),
                     bg=T["BTN"], fg=rcol, width=9, anchor="w").pack(side="left")
            tk.Label(row, text=f"vs  {h['vs']}", font=("Consolas",10),
                     bg=T["BTN"], fg=T["TEXT"]).pack(side="left", padx=8)
            tk.Label(row, text=h["time"], font=("Consolas",9),
                     bg=T["BTN"], fg=T["DIM"]).pack(side="right")


def get_rank(wins, total):
    if total == 0:      return "🌱 Rookie"
    wr = wins/total
    if wins >= 50:      return "👑 Legend"
    if wins >= 25:      return "💎 Diamond"
    if wins >= 10:      return "🥇 Gold"
    if wr >= 0.6:       return "🥈 Silver"
    return              "🥉 Bronze"

def draw_ring(canvas, wins, draws, losses, total):
    x, y, r = 45, 45, 36
    canvas.create_oval(x-r, y-r, x+r, y+r, outline=T["BTN"], width=8)
    if total == 0:
        canvas.create_text(x, y, text="—", fill=T["DIM"], font=("Consolas",14,"bold"))
        return
    import math
    start = -90
    for val, col in [(wins,T["GRN"]),(draws,T["YLW"]),(losses,T["RED"])]:
        extent = (val/total)*360
        if extent > 0:
            canvas.create_arc(x-r, y-r, x+r, y+r,
                              start=start, extent=extent,
                              outline=col, width=8, style="arc")
            start += extent
    wr = int(wins/total*100)
    canvas.create_text(x, y, text=f"{wr}%", fill=T["TEXT"],
                       font=("Consolas",13,"bold"))


# ══════════════════════════════════════════
#  SCREEN 2 – GAME
# ══════════════════════════════════════════
def show_game_screen():
    global board, current_turn
    clear_window()
    buttons.clear()
    board[:] = [""] * 9
    current_turn = "X"
    score["X"] = 0; score["O"] = 0; score["Draw"] = 0
    game_history.clear()
    build_game_ui()

def build_game_ui():
    # ── Top bar ──
    topbar = tk.Frame(root, bg=T["TOPBAR"], pady=8)
    topbar.pack(fill="x", side="top")

    mk_topbtn(topbar, "← Back", show_setup_screen).pack(side="left", padx=12)
    tk.Label(topbar, text="⚔  BATTLE ARENA", font=("Consolas",15,"bold"),
             bg=T["TOPBAR"], fg=T["TEXT"]).pack(side="left", padx=8)

    if game_mode == "computer":
        dcol = {"easy":T["GRN"],"medium":T["YLW"],"hard":T["RED"]}[difficulty]
        tk.Label(topbar, text=f"  {difficulty.upper()}  ",
                 font=("Consolas",9,"bold"), bg=dcol, fg=T["BG"]).pack(side="left", padx=6)

    sub = f"{player1_name}  ⚔  {'Computer' if game_mode=='computer' else player2_name}"
    tk.Label(topbar, text=sub, font=("Consolas",11), bg=T["TOPBAR"], fg=T["DIM"]).pack(side="left", padx=10)

    right_top = tk.Frame(topbar, bg=T["TOPBAR"]); right_top.pack(side="right", padx=12)
    mk_topbtn(right_top, "📊 Dashboard", show_dashboard_select).pack(side="left", padx=4)
    mk_topbtn(right_top, "⚙ Settings",  show_settings).pack(side="left", padx=4)

    # Toggle music button
    def mus_toggle():
        toggle_music()
        mus_btn.config(text="🔊 Music ON" if music_on else "🔇 Music OFF")
    mus_btn = tk.Button(right_top,
                        text="🔊 Music ON" if music_on else "🔇 Music OFF",
                        font=("Consolas",9,"bold"),
                        bg=T["BTN"], fg=T["MID"],
                        relief="flat", bd=0, padx=10, pady=4,
                        cursor="hand2", command=mus_toggle)
    mus_btn.pack(side="left", padx=4)

    mk_topbtn(right_top, "🔄 New Game", reset_board).pack(side="left", padx=4)

    # ── Main area ──
    main = tk.Frame(root, bg=T["BG"])
    main.pack(fill="both", expand=True)
    main.columnconfigure(0, weight=3)
    main.columnconfigure(1, weight=2)
    main.rowconfigure(0, weight=1)

    # ── LEFT: Board ──
    left = tk.Frame(main, bg=T["BG"])
    left.grid(row=0, column=0, sticky="nsew", padx=(24,10), pady=20)
    left.rowconfigure(1, weight=1)
    left.columnconfigure(0, weight=1)

    global status_label
    status_label = tk.Label(left, font=("Consolas",15,"bold"),
                            bg=T["BG"], fg=T["ACC"], anchor="center")
    status_label.grid(row=0, column=0, pady=(0,14), sticky="ew")
    update_status_label()

    global game_frame
    game_frame = tk.Frame(left, bg=T["BG"])
    game_frame.grid(row=1, column=0)

    for i in range(9):
        btn = tk.Button(
            game_frame, text="",
            font=("Consolas",32,"bold"),
            width=4, height=2,
            bg=T["BTN"], fg=T["TEXT"],
            activebackground=T["BTN_HOV"],
            activeforeground=T["TEXT"],
            relief="flat", bd=0, cursor="hand2",
            command=lambda i=i: on_cell_click(i)
        )
        btn.grid(row=i//3, column=i%3, padx=6, pady=6)
        # Hover effect
        def make_hover(b, idx):
            b.bind("<Enter>", lambda e, b=b, i=idx: b.config(bg=T["BTN_HOV"]) if board[i]=="" else None)
            b.bind("<Leave>", lambda e, b=b, i=idx: b.config(bg=T["BTN"] if board[i]=="" else b.cget("bg")))
        make_hover(btn, i)
        buttons.append(btn)

    tk.Label(left, text="⌨  Numpad: 7 8 9 / 4 5 6 / 1 2 3",
             font=("Consolas",9), bg=T["BG"], fg=T["DIM"]).grid(row=2, column=0, pady=(14,0))

    # ── RIGHT: Dashboard ──
    right = tk.Frame(main, bg=T["CARD"])
    right.grid(row=0, column=1, sticky="nsew", padx=(10,24), pady=20)
    right.columnconfigure(0, weight=1)

    # Scoreboard
    tk.Label(right, text="SCOREBOARD", font=("Consolas",10,"bold"),
             bg=T["CARD"], fg=T["DIM"]).pack(pady=(16,8))
    score_row = tk.Frame(right, bg=T["CARD"]); score_row.pack(fill="x", padx=14)

    global score_x_lbl, score_d_lbl, score_o_lbl
    p2s = "CPU" if game_mode=="computer" else player2_name[:7]
    score_x_lbl = score_box(score_row, player1_name[:7], T["ACC"])
    score_d_lbl = score_box(score_row, "DRAW",           T["YLW"])
    score_o_lbl = score_box(score_row, p2s,              T["RED"])

    # Win Rate
    tk.Label(right, text="WIN RATE", font=("Consolas",9,"bold"),
             bg=T["CARD"], fg=T["DIM"]).pack(pady=(18,6))
    global wr_canvas
    wr_canvas = tk.Canvas(right, height=22, bg=T["CARD"], highlightthickness=0)
    wr_canvas.pack(fill="x", padx=14)
    global wr_labels_frame
    wr_labels_frame = tk.Frame(right, bg=T["CARD"])
    wr_labels_frame.pack(fill="x", padx=14)
    draw_winrate_bar()

    tk.Frame(right, bg=T["MID"], height=1).pack(fill="x", padx=14, pady=(16,0))

    # History
    tk.Label(right, text="MATCH HISTORY", font=("Consolas",9,"bold"),
             bg=T["CARD"], fg=T["DIM"]).pack(pady=(10,6))
    global history_inner
    history_inner = tk.Frame(right, bg=T["CARD"])
    history_inner.pack(fill="both", expand=True, padx=14)
    update_history_display()

    tk.Frame(right, bg=T["MID"], height=1).pack(fill="x", padx=14, pady=(8,0))

    global stats_frame
    stats_frame = tk.Frame(right, bg=T["CARD"])
    stats_frame.pack(fill="x", padx=14, pady=(10,16))
    update_stats()

    root.bind("<Key>", on_key_press)


# ─────────────────────────────────────────
# UI HELPERS
# ─────────────────────────────────────────
def mk_topbtn(parent, text, cmd):
    btn = tk.Button(parent, text=text, font=("Consolas",9,"bold"),
                    bg=T["BTN"], fg=T["MID"], relief="flat", bd=0,
                    padx=10, pady=5, cursor="hand2", command=cmd)
    btn.bind("<Enter>", lambda e: btn.config(fg=T["TEXT"]))
    btn.bind("<Leave>", lambda e: btn.config(fg=T["MID"]))
    return btn

def lbl_styled(parent, text, color):
    return tk.Label(parent, text=text, font=("Consolas",11,"bold"),
                    bg=parent.cget("bg"), fg=color)

def styled_entry(parent, placeholder=""):
    e = tk.Entry(parent, font=("Consolas",13),
                 bg=T["BTN"], fg=T["TEXT"],
                 insertbackground=T["TEXT"],
                 relief="flat", bd=0, width=24)
    e.insert(0, placeholder)
    e.bind("<FocusIn>",  lambda ev: e.delete(0,"end") if e.get()==placeholder else None)
    e.bind("<FocusOut>", lambda ev: e.insert(0,placeholder) if e.get()=="" else None)
    return e

def styled_check(parent, text, var, cmd):
    return tk.Checkbutton(parent, text=text, variable=var,
                          font=("Consolas",11), bg=parent.cget("bg"),
                          fg=T["TEXT"], selectcolor=T["BTN"],
                          activebackground=parent.cget("bg"),
                          activeforeground=T["ACC"],
                          command=cmd)

def score_box(parent, label, color):
    f = tk.Frame(parent, bg=T["BG"], padx=10, pady=10)
    f.pack(side="left", expand=True, fill="both", padx=3)
    tk.Label(f, text=label, font=("Consolas",8,"bold"),
             bg=T["BG"], fg=T["DIM"]).pack()
    lbl = tk.Label(f, text="0", font=("Consolas",26,"bold"),
                   bg=T["BG"], fg=color)
    lbl.pack()
    return lbl


# ─────────────────────────────────────────
# WIN RATE BAR
# ─────────────────────────────────────────
def draw_winrate_bar():
    wr_canvas.update_idletasks()
    W = wr_canvas.winfo_width() or 200
    total = score["X"] + score["O"] + score["Draw"]
    wr_canvas.delete("all")
    for w in wr_labels_frame.winfo_children(): w.destroy()

    if total == 0:
        wr_canvas.create_rectangle(0,0,W,22, fill=T["BTN"], outline="")
        tk.Label(wr_labels_frame, text="No games yet", font=("Consolas",9),
                 bg=T["CARD"], fg=T["DIM"]).pack()
        return

    px = int(W * score["X"] / total)
    pd = int(W * score["Draw"] / total)
    po = W - px - pd
    x = 0
    if px>0: wr_canvas.create_rectangle(x,0,x+px,22,fill=T["ACC"],outline=""); x+=px
    if pd>0: wr_canvas.create_rectangle(x,0,x+pd,22,fill=T["YLW"],outline=""); x+=pd
    if po>0: wr_canvas.create_rectangle(x,0,x+po,22,fill=T["RED"],outline="")

    p1pct = round(score["X"]/total*100)
    drpct = round(score["Draw"]/total*100)
    p2pct = 100-p1pct-drpct
    p2n   = "CPU" if game_mode=="computer" else player2_name[:6]
    lf = tk.Frame(wr_labels_frame, bg=T["CARD"]); lf.pack(fill="x")
    tk.Label(lf,text=f"● {player1_name[:8]}: {p1pct}%",font=("Consolas",9),bg=T["CARD"],fg=T["ACC"]).pack(side="left",padx=(0,8))
    tk.Label(lf,text=f"● Draw: {drpct}%",font=("Consolas",9),bg=T["CARD"],fg=T["YLW"]).pack(side="left",padx=(0,8))
    tk.Label(lf,text=f"● {p2n}: {p2pct}%",font=("Consolas",9),bg=T["CARD"],fg=T["RED"]).pack(side="left")


# ─────────────────────────────────────────
# STATS
# ─────────────────────────────────────────
def update_stats():
    for w in stats_frame.winfo_children(): w.destroy()
    total  = score["X"] + score["O"] + score["Draw"]
    streak = calc_streak()
    for label, val in [("GAMES", str(total)), ("STREAK", streak)]:
        f = tk.Frame(stats_frame, bg=T["BG"], padx=10, pady=6)
        f.pack(side="left", expand=True, fill="both", padx=3)
        tk.Label(f, text=label, font=("Consolas",8), bg=T["BG"], fg=T["DIM"]).pack()
        tk.Label(f, text=val, font=("Consolas",14,"bold"), bg=T["BG"], fg=T["TEXT"]).pack()

def calc_streak():
    if not game_history: return "—"
    streak_name = game_history[-1]["winner"]
    count = 0
    for h in reversed(game_history):
        if h["winner"] == streak_name: count += 1
        else: break
    if streak_name == "Draw": return f"🤝 ×{count}"
    tag = player1_name[:5] if streak_name==player1_name else ("CPU" if game_mode=="computer" else player2_name[:5])
    return f"🔥 {tag} ×{count}"


# ─────────────────────────────────────────
# HISTORY
# ─────────────────────────────────────────
def update_history_display():
    for w in history_inner.winfo_children(): w.destroy()
    if not game_history:
        tk.Label(history_inner, text="No matches yet...",
                 font=("Consolas",10), bg=T["CARD"], fg=T["DIM"]).pack(anchor="w")
        return
    for i, h in enumerate(reversed(game_history)):
        w = h["winner"]
        if w == "Draw":    color, icon = T["YLW"], "🤝"
        elif w == player1_name: color, icon = T["GRN"], "🏆"
        else:               color, icon = T["RED"], "💻" if game_mode=="computer" else "🎮"
        row = tk.Frame(history_inner, bg=T["BG"] if i%2==0 else T["CARD"])
        row.pack(fill="x", pady=1)
        tk.Label(row, text=f" #{len(game_history)-i}", font=("Consolas",9),
                 bg=row["bg"], fg=T["DIM"], width=4).pack(side="left")
        tk.Label(row, text=f"{icon} {w}", font=("Consolas",10,"bold"),
                 bg=row["bg"], fg=color).pack(side="left", padx=4)
        tk.Label(row, text=h["time"], font=("Consolas",8),
                 bg=row["bg"], fg=T["DIM"]).pack(side="right", padx=6)

def add_history(winner_name):
    game_history.append({
        "winner": winner_name,
        "time":   datetime.now().strftime("%H:%M"),
    })
    if len(game_history) > 10:
        game_history.pop(0)
    update_history_display()
    draw_winrate_bar()
    update_stats()


# ─────────────────────────────────────────
# SCORES
# ─────────────────────────────────────────
def refresh_scores():
    score_x_lbl.config(text=str(score["X"]))
    score_o_lbl.config(text=str(score["O"]))
    score_d_lbl.config(text=str(score["Draw"]))

def update_status_label():
    name  = player1_name if current_turn=="X" else (player2_name if game_mode=="2player" else "Computer")
    color = T["ACC"] if current_turn=="X" else T["RED"]
    mark  = "X" if current_turn=="X" else "O"
    status_label.config(text=f"  {name}'s Turn  ({mark})  ", fg=color)


# ─────────────────────────────────────────
# BOARD LOGIC
# ─────────────────────────────────────────
def check_winner(player):
    for combo in winning_combinations:
        if all(board[pos]==player for pos in combo):
            return combo
    return None

def is_draw():
    return "" not in board

def disable_board():
    for btn in buttons: btn.config(state="disabled")

def reset_board():
    global board, current_turn
    board[:] = [""] * 9
    current_turn = "X"
    for btn in buttons:
        btn.config(text="", state="normal", bg=T["BTN"], fg=T["TEXT"])
    update_status_label()


# ─────────────────────────────────────────
# MOVES
# ─────────────────────────────────────────
def on_cell_click(index):
    if board[index] != "": return
    if game_mode == "computer" and current_turn == "O": return
    play_sfx_click()
    make_move(index, current_turn)

def make_move(index, player):
    global current_turn
    cmap = {"X": T["ACC"], "O": T["RED"]}
    bmap = {"X": "#1a1a3a", "O": "#2a1a2a"}

    board[index] = player
    buttons[index].config(text=player, state="disabled",
                          fg=cmap[player], bg=bmap[player])

    combo = check_winner(player)
    if combo:
        wname = player1_name if player=="X" else (player2_name if game_mode=="2player" else "Computer")
        score[player] += 1
        refresh_scores()
        record_result(player1_name,
                      player2_name if game_mode=="2player" else "Computer",
                      wname)
        add_history(wname)
        status_label.config(text=f"  🏆  {wname} Wins!  ", fg=cmap[player])
        play_sfx_win()
        flash_winning_cells(combo)
        root.after(600, lambda: messagebox.showinfo("Game Over",
            f"{'🎉 Congratulations! ' if player=='X' else ''}{wname} Wins!\n\nHit New Game to play again."))
        disable_board()
        return

    if is_draw():
        score["Draw"] += 1
        refresh_scores()
        record_result(player1_name,
                      player2_name if game_mode=="2player" else "Computer",
                      "Draw")
        add_history("Draw")
        status_label.config(text="  🤝  It's a Draw!  ", fg=T["YLW"])
        messagebox.showinfo("Game Over", "It's a Draw! 🤝")
        return

    current_turn = "O" if player=="X" else "X"
    update_status_label()

    if game_mode=="computer" and current_turn=="O":
        status_label.config(text="  🤖  Computer Thinking...  ", fg=T["DIM"])
        root.after(500, do_computer_move)


# ─────────────────────────────────────────
# AI
# ─────────────────────────────────────────
def get_empty(): return [i for i in range(9) if board[i]==""]

def check_board_winner(b, p):
    for c in winning_combinations:
        if all(b[i]==p for i in c): return True
    return False

def minimax(b, is_max, depth, alpha, beta):
    if check_board_winner(b,"O"): return 10-depth
    if check_board_winner(b,"X"): return depth-10
    if "" not in b: return 0
    if is_max:
        best=-100
        for i in range(9):
            if b[i]=="":
                b[i]="O"; best=max(best,minimax(b,False,depth+1,alpha,beta)); b[i]=""
                alpha=max(alpha,best)
                if beta<=alpha: break
        return best
    else:
        best=100
        for i in range(9):
            if b[i]=="":
                b[i]="X"; best=min(best,minimax(b,True,depth+1,alpha,beta)); b[i]=""
                beta=min(beta,best)
                if beta<=alpha: break
        return best

def best_move_hard():
    bv,bi=-100,-1; tmp=board[:]
    for i in range(9):
        if tmp[i]=="":
            tmp[i]="O"; v=minimax(tmp,False,0,-100,100); tmp[i]=""
            if v>bv: bv=v; bi=i
    return bi

def best_move_medium():
    for i in get_empty():
        board[i]="O"
        if check_winner("O"): board[i]=""; return i
        board[i]=""
    for i in get_empty():
        board[i]="X"
        if check_winner("X"): board[i]=""; return i
        board[i]=""
    return random.choice(get_empty())

def do_computer_move():
    e = get_empty()
    if not e: return
    if difficulty=="easy":    move=random.choice(e)
    elif difficulty=="medium": move=best_move_medium()
    else:                      move=best_move_hard()
    make_move(move,"O")


# ─────────────────────────────────────────
# KEYBOARD
# ─────────────────────────────────────────
def on_key_press(event):
    if event.char in NUMPAD_MAP:
        on_cell_click(NUMPAD_MAP[event.char])


# ─────────────────────────────────────────
# LAUNCH
# ─────────────────────────────────────────
show_splash()
root.mainloop()'''



import tkinter as tk
from tkinter import messagebox, ttk
import random
from datetime import datetime
import json
import os
import threading

# ─────────────────────────────────────────
# SOUND SYSTEM (pygame optional)
# ─────────────────────────────────────────
SOUND_ENABLED = False
pygame_music  = None

try:
    import pygame
    pygame.mixer.init()
    SOUND_ENABLED = True
except Exception:
    pass

MUSIC_FILES = ["free_fire.mp3"]
current_track_index = 0
music_on   = True
sfx_on     = True
volume_val = 0.5

def play_music():
    global current_track_index
    if not SOUND_ENABLED or not music_on:
        return
    path = MUSIC_FILES[current_track_index % len(MUSIC_FILES)]
    try:
        pygame.mixer.music.load(path)
        pygame.mixer.music.set_volume(volume_val)
        pygame.mixer.music.play(-1)
    except Exception as e:
        print(f"Music error: {e}")
        pass

def stop_music():
    if SOUND_ENABLED:
        try:
            pygame.mixer.music.stop()
        except Exception:
            pass

def toggle_music():
    global music_on
    music_on = not music_on
    if music_on:
        play_music()
    else:
        stop_music()

def set_volume(val):
    global volume_val
    volume_val = float(val)
    if SOUND_ENABLED:
        try:
            pygame.mixer.music.set_volume(volume_val)
        except Exception:
            pass

def play_sfx_click():
    if not SOUND_ENABLED or not sfx_on:
        return
    try:
        buf = pygame.mixer.Sound(buffer=bytes([
            128 + int(64 * __import__('math').sin(i * 0.5)) for i in range(2000)
        ]))
        buf.set_volume(volume_val * 0.4)
        buf.play()
    except Exception:
        pass

def play_sfx_win():
    if not SOUND_ENABLED or not sfx_on:
        return
    try:
        data = []
        for i in range(8000):
            freq = 440 + (i / 8000) * 440
            data.append(128 + int(60 * __import__('math').sin(i * freq / 4000)))
        buf = pygame.mixer.Sound(buffer=bytes(data))
        buf.set_volume(volume_val * 0.5)
        buf.play()
    except Exception:
        pass

# ─────────────────────────────────────────
# THEMES
# ─────────────────────────────────────────
THEMES = {
    "Neon Dark": {
        "BG": "#0f0f1a", "CARD": "#16162a", "ACC": "#00d4ff",
        "RED": "#ff4466", "GRN": "#00ff99", "YLW": "#ffaa00",
        "DIM": "#555577", "MID": "#7777aa", "TEXT": "#ffffff",
        "BTN": "#1e1e3a", "BTN_HOV": "#2a2a50", "TOPBAR": "#0a0a14"
    },
    "Light": {
        "BG": "#f0f4f8", "CARD": "#ffffff", "ACC": "#2563eb",
        "RED": "#dc2626", "GRN": "#16a34a", "YLW": "#d97706",
        "DIM": "#94a3b8", "MID": "#64748b", "TEXT": "#1e293b",
        "BTN": "#e2e8f0", "BTN_HOV": "#cbd5e1", "TOPBAR": "#1e293b"
    },
    "Ocean": {
        "BG": "#0a192f", "CARD": "#112240", "ACC": "#64ffda",
        "RED": "#ff6b9d", "GRN": "#64ffda", "YLW": "#ffd700",
        "DIM": "#4a6fa5", "MID": "#8892b0", "TEXT": "#ccd6f6",
        "BTN": "#1d3461", "BTN_HOV": "#233f75", "TOPBAR": "#060e1f"
    },
    "Sunset": {
        "BG": "#1a0a2e", "CARD": "#2d1b4e", "ACC": "#ff6b35",
        "RED": "#ff3864", "GRN": "#36d399", "YLW": "#fbbd23",
        "DIM": "#7c5cbf", "MID": "#a78bda", "TEXT": "#f4d9ff",
        "BTN": "#3d2a6e", "BTN_HOV": "#4e3a85", "TOPBAR": "#120820"
    },
}

current_theme_name = "Neon Dark"
T = THEMES[current_theme_name]

def apply_theme(name):
    global T, current_theme_name
    current_theme_name = name
    T = THEMES[name]

# ─────────────────────────────────────────
# DATA PERSISTENCE
# ─────────────────────────────────────────
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ttt_data.json")

def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r") as f:
                return json.load(f)
        except Exception:
            pass
    return {}

def save_data(data):
    try:
        with open(DATA_FILE, "w") as f:
            json.dump(data, f, indent=2)
    except Exception:
        pass

all_data = load_data()

def get_player_data(name):
    if name not in all_data:
        all_data[name] = {"wins": 0, "losses": 0, "draws": 0, "history": []}
    return all_data[name]

def record_result(p1, p2, winner_name):
    for name in [p1, p2]:
        pd = get_player_data(name)
        if winner_name == "Draw":
            pd["draws"] += 1
        elif winner_name == name:
            pd["wins"] += 1
        else:
            pd["losses"] += 1
        pd["history"].append({
            "vs": p2 if name == p1 else p1,
            "result": "Win" if winner_name == name else ("Draw" if winner_name == "Draw" else "Loss"),
            "time": datetime.now().strftime("%d %b %H:%M"),
        })
        if len(pd["history"]) > 30:
            pd["history"] = pd["history"][-30:]
    save_data(all_data)

# ─────────────────────────────────────────
# TOP 5 LEADERBOARD PERSISTENCE
# ─────────────────────────────────────────
LEADERBOARD_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ttt_leaderboard.json")

def load_leaderboard():
    if os.path.exists(LEADERBOARD_FILE):
        try:
            with open(LEADERBOARD_FILE, "r") as f:
                return json.load(f)
        except Exception:
            pass
    return []

def save_leaderboard(lb):
    try:
        with open(LEADERBOARD_FILE, "w") as f:
            json.dump(lb, f, indent=2)
    except Exception:
        pass

def update_leaderboard(winner_name, loser_name, time_str):
    """Add a win to leaderboard. Keeps top 5 unique entries by wins."""
    if winner_name in ("Draw", "Computer"):
        return
    lb = load_leaderboard()

    # Find existing entry for this player
    existing = next((e for e in lb if e["name"] == winner_name), None)
    if existing:
        existing["wins"] += 1
        existing["last_win"] = time_str
        existing["last_vs"] = loser_name
    else:
        lb.append({
            "name": winner_name,
            "wins": 1,
            "last_win": time_str,
            "last_vs": loser_name,
        })

    # Sort by wins descending, keep top 5
    lb.sort(key=lambda x: x["wins"], reverse=True)
    lb = lb[:5]
    save_leaderboard(lb)

# ─────────────────────────────────────────
# GLOBAL GAME STATE
# ─────────────────────────────────────────
board          = [""] * 9
buttons        = []
game_history   = []

player1_name   = "Player 1"
player2_name   = "Player 2"
game_mode      = "computer"
difficulty     = "easy"
current_turn   = "X"
score          = {"X": 0, "O": 0, "Draw": 0}

winning_combinations = [
    [0,1,2],[3,4,5],[6,7,8],
    [0,3,6],[1,4,7],[2,5,8],
    [0,4,8],[2,4,6]
]
NUMPAD_MAP = {"7":0,"8":1,"9":2,"4":3,"5":4,"6":5,"1":6,"2":7,"3":8}

status_label = None
score_x_lbl = score_o_lbl = score_d_lbl = None
wr_canvas = wr_labels_frame = None
history_inner = stats_frame = None

# ─────────────────────────────────────────
# ROOT WINDOW
# ─────────────────────────────────────────
root = tk.Tk()
root.title("Tic Tac Toe  ✦  Battle Arena")
root.geometry("980x660")
root.minsize(800, 580)
root.resizable(True, True)
root.configure(bg=T["BG"])

# ─────────────────────────────────────────
# ANIMATION HELPERS
# ─────────────────────────────────────────
def animate_splash_text(label, texts, idx=0, repeat=True):
    if not label.winfo_exists():
        return
    label.config(text=texts[idx % len(texts)])
    root.after(2000, lambda: animate_splash_text(label, texts, idx+1, repeat))

def pulse_widget(widget, color1, color2, steps=8, current=0):
    if not widget.winfo_exists():
        return
    ratio = abs((current % (steps*2)) - steps) / steps
    r1,g1,b1 = root.winfo_rgb(color1)
    r2,g2,b2 = root.winfo_rgb(color2)
    r = int(r1 + (r2-r1)*ratio) >> 8
    g = int(g1 + (g2-g1)*ratio) >> 8
    b = int(b1 + (b2-b1)*ratio) >> 8
    col = f"#{r:02x}{g:02x}{b:02x}"
    try:
        widget.config(fg=col)
    except Exception:
        return
    root.after(80, lambda: pulse_widget(widget, color1, color2, steps, current+1))

def flash_winning_cells(combo, count=6, on=True):
    if count <= 0:
        for i in combo:
            buttons[i].config(bg=T["GRN"], fg=T["BG"])
        return
    color = T["GRN"] if on else T["BTN"]
    for i in combo:
        if i < len(buttons) and buttons[i].winfo_exists():
            buttons[i].config(bg=color)
    root.after(180, lambda: flash_winning_cells(combo, count-1, not on))

# ─────────────────────────────────────────
# CLEAR WINDOW
# ─────────────────────────────────────────
def clear_window():
    for w in root.winfo_children():
        w.destroy()
    root.configure(bg=T["BG"])

# ══════════════════════════════════════════
#  SPLASH SCREEN
# ══════════════════════════════════════════
def show_splash():
    clear_window()
    root.unbind("<Key>")

    canvas = tk.Canvas(root, bg=T["BG"], highlightthickness=0)
    canvas.pack(fill="both", expand=True)

    def draw_grid_bg():
        canvas.delete("grid")
        w = canvas.winfo_width() or 980
        h = canvas.winfo_height() or 660
        for x in range(0, w, 60):
            canvas.create_line(x, 0, x, h, fill=T["BTN"], width=1, tags="grid")
        for y in range(0, h, 60):
            canvas.create_line(0, y, w, y, fill=T["BTN"], width=1, tags="grid")

    canvas.after(50, draw_grid_bg)
    canvas.bind("<Configure>", lambda e: draw_grid_bg())

    # ── Two-column layout: left = title/buttons, right = leaderboard ──
    outer = tk.Frame(canvas, bg=T["BG"])
    canvas.create_window(490, 330, window=outer, anchor="center")

    cols = tk.Frame(outer, bg=T["BG"])
    cols.pack()

    # ── LEFT column ──
    left_col = tk.Frame(cols, bg=T["BG"])
    left_col.pack(side="left", padx=(0, 40))

    # Grid icon
    icon_frame = tk.Frame(left_col, bg=T["BG"])
    icon_frame.pack(pady=(0, 10))
    grid_chars = ["X","O","X","O","X","O","X","O","X"]
    colors_ic  = [T["ACC"],T["RED"],T["ACC"],T["RED"],T["ACC"],T["RED"],T["ACC"],T["RED"],T["ACC"]]
    for idx, (ch, col) in enumerate(zip(grid_chars, colors_ic)):
        lbl = tk.Label(icon_frame, text=ch, font=("Consolas",22,"bold"),
                       bg=T["BTN"], fg=col, width=2, height=1, relief="flat")
        lbl.grid(row=idx//3, column=idx%3, padx=3, pady=3)

    tk.Label(left_col, text="TIC  TAC  TOE",
             font=("Consolas", 40, "bold"), bg=T["BG"], fg=T["TEXT"]).pack(pady=(14,4))
    tk.Label(left_col, text="B A T T L E   A R E N A",
             font=("Consolas", 12), bg=T["BG"], fg=T["ACC"]).pack(pady=(0,4))

    sub = tk.Label(left_col, text="The ultimate showdown awaits...",
                   font=("Consolas", 11, "italic"), bg=T["BG"], fg=T["DIM"])
    sub.pack(pady=(0, 24))
    animate_splash_text(sub, [
        "The ultimate showdown awaits...",
        "Who will claim victory? ⚔",
        "Strategy. Wit. Domination. 🎯",
        "Press START to enter the arena 🔥",
    ])

    def on_enter(e): btn.config(bg=T["ACC"], fg=T["BG"])
    def on_leave(e): btn.config(bg=T["BTN"], fg=T["ACC"])

    btn = tk.Button(left_col, text="  ▶   ENTER THE ARENA  ",
                    font=("Consolas", 14, "bold"),
                    bg=T["BTN"], fg=T["ACC"],
                    activebackground=T["ACC"], activeforeground=T["BG"],
                    relief="flat", bd=0, padx=26, pady=12,
                    cursor="hand2", command=show_setup_screen)
    btn.pack(pady=(0, 14))
    btn.bind("<Enter>", on_enter)
    btn.bind("<Leave>", on_leave)
    pulse_widget(btn, T["ACC"], T["MID"])

    tk.Label(left_col, text="v2.0  ✦  Battle Edition",
             font=("Consolas", 9), bg=T["BG"], fg=T["DIM"]).pack()

    # ── RIGHT column: Top 5 Leaderboard ──
    right_col = tk.Frame(cols, bg=T["CARD"], padx=20, pady=18)
    right_col.pack(side="left", anchor="n")

    tk.Label(right_col, text="🏆  TOP 5  LEGENDS",
             font=("Consolas", 11, "bold"), bg=T["CARD"], fg=T["YLW"]).pack(anchor="w", pady=(0,12))

    lb = load_leaderboard()
    medals = ["🥇", "🥈", "🥉", "  4.", "  5."]

    if not lb:
        tk.Label(right_col, text="No winners yet.\nPlay to claim glory! ⚔",
                 font=("Consolas", 10), bg=T["CARD"], fg=T["DIM"],
                 justify="left").pack(anchor="w", pady=8)
    else:
        for i, entry in enumerate(lb):
            row = tk.Frame(right_col, bg=T["BTN"], padx=12, pady=8)
            row.pack(fill="x", pady=3)

            medal_lbl = tk.Label(row, text=medals[i], font=("Consolas", 13),
                                 bg=T["BTN"], fg=T["YLW"])
            medal_lbl.pack(side="left")

            info = tk.Frame(row, bg=T["BTN"])
            info.pack(side="left", padx=(8,0))

            name_col = T["ACC"] if i == 0 else T["TEXT"]
            tk.Label(info, text=entry["name"], font=("Consolas", 11, "bold"),
                     bg=T["BTN"], fg=name_col).pack(anchor="w")
            tk.Label(info, text=f"{entry['wins']} wins  ·  {entry['last_win']}",
                     font=("Consolas", 8), bg=T["BTN"], fg=T["DIM"]).pack(anchor="w")

        # Pad remaining slots
        for i in range(len(lb), 5):
            row = tk.Frame(right_col, bg=T["BTN"], padx=12, pady=8)
            row.pack(fill="x", pady=3)
            tk.Label(row, text=f"{medals[i]}  —  empty slot",
                     font=("Consolas", 10), bg=T["BTN"], fg=T["DIM"]).pack(side="left")

    tk.Label(right_col, text="Saves permanently  •  Even after closing",
             font=("Consolas", 8), bg=T["CARD"], fg=T["DIM"]).pack(pady=(12,0))

    play_music()


# ══════════════════════════════════════════
#  SCREEN 1 – SETUP
# ══════════════════════════════════════════
def show_setup_screen():
    global selected_mode, selected_diff
    clear_window()
    buttons.clear()
    board[:] = [""] * 9
    root.unbind("<Key>")

    topbar = tk.Frame(root, bg=T["TOPBAR"], pady=10)
    topbar.pack(fill="x", side="top")
    tk.Label(topbar, text="⚔  BATTLE ARENA", font=("Consolas",15,"bold"),
             bg=T["TOPBAR"], fg=T["TEXT"]).pack(side="left", padx=16)

    nav_right = tk.Frame(topbar, bg=T["TOPBAR"])
    nav_right.pack(side="right", padx=12)
    mk_topbtn(nav_right, "📊 Dashboard", show_dashboard_select).pack(side="left", padx=4)
    mk_topbtn(nav_right, "⚙ Settings",  show_settings).pack(side="left", padx=4)
    mk_topbtn(nav_right, "🏠 Splash",   show_splash).pack(side="left", padx=4)

    outer = tk.Frame(root, bg=T["BG"])
    outer.place(relx=0.5, rely=0.52, anchor="center")

    tk.Label(outer, text="GAME SETUP",
             font=("Consolas",28,"bold"), bg=T["BG"], fg=T["TEXT"]).pack(pady=(0,4))
    tk.Label(outer, text="Configure your match",
             font=("Consolas",12), bg=T["BG"], fg=T["DIM"]).pack(pady=(0,22))

    card = tk.Frame(outer, bg=T["CARD"], padx=44, pady=32)
    card.pack()

    lbl_styled(card, "Player 1  (X)", T["ACC"]).grid(row=0, column=0, sticky="w", pady=(0,4))
    p1_entry = styled_entry(card, "Player 1")
    p1_entry.grid(row=1, column=0, sticky="ew", ipady=8, pady=(0,20))

    lbl_styled(card, "Game Mode", T["ACC"]).grid(row=2, column=0, sticky="w", pady=(0,6))
    mode_frame = tk.Frame(card, bg=T["CARD"])
    mode_frame.grid(row=3, column=0, sticky="w")
    selected_mode = tk.StringVar(value="computer")

    mode_btns = []
    def make_mode_btn(text, value):
        def sel():
            selected_mode.set(value)
            for b in mode_btns: b.config(bg=T["BTN"], fg=T["MID"])
            btn.config(bg=T["ACC"], fg=T["BG"])
            if value == "computer":
                diff_frame.grid(); p2_frame.grid_remove()
            else:
                diff_frame.grid_remove(); p2_frame.grid()
        btn = tk.Button(mode_frame, text=text, font=("Consolas",11,"bold"),
                        bg=T["BTN"], fg=T["MID"], relief="flat", bd=0,
                        padx=18, pady=10, cursor="hand2", command=sel)
        return btn

    b1 = make_mode_btn("🤖  vs Computer", "computer")
    b2 = make_mode_btn("👥  2 Players",   "2player")
    b1.pack(side="left", padx=(0,8)); b2.pack(side="left")
    mode_btns.extend([b1,b2])
    b1.config(bg=T["ACC"], fg=T["BG"])

    p2_frame = tk.Frame(card, bg=T["CARD"])
    p2_frame.grid(row=4, column=0, sticky="ew", pady=(16,0))
    p2_frame.grid_remove()
    lbl_styled(p2_frame, "Player 2  (O)", T["RED"]).pack(anchor="w", pady=(0,4))
    p2_entry = styled_entry(p2_frame, "Player 2")
    p2_entry.pack(fill="x", ipady=8)

    diff_frame = tk.Frame(card, bg=T["CARD"])
    diff_frame.grid(row=4, column=0, sticky="ew", pady=(16,0))
    lbl_styled(diff_frame, "Difficulty", T["ACC"]).pack(anchor="w", pady=(0,6))
    df2 = tk.Frame(diff_frame, bg=T["CARD"]); df2.pack(anchor="w")
    selected_diff = tk.StringVar(value="easy")
    diff_btns = []
    DCOL = {"easy":T["GRN"], "medium":T["YLW"], "hard":T["RED"]}
    def make_diff_btn(text, value):
        def sel():
            selected_diff.set(value)
            for db in diff_btns: db.config(bg=T["BTN"], fg=T["MID"])
            btn.config(bg=DCOL[value], fg=T["BG"])
        btn = tk.Button(df2, text=text, font=("Consolas",10,"bold"),
                        bg=T["BTN"], fg=T["MID"], relief="flat", bd=0,
                        padx=14, pady=8, cursor="hand2", command=sel)
        return btn
    for t,v in [("🟢 Easy","easy"),("🟡 Medium","medium"),("🔴 Hard","hard")]:
        b = make_diff_btn(t,v); b.pack(side="left", padx=(0,6)); diff_btns.append(b)
    diff_btns[0].config(bg=T["GRN"], fg=T["BG"])

    def start_game():
        global player1_name, player2_name, game_mode, difficulty
        player1_name = p1_entry.get().strip() or "Player 1"
        game_mode    = selected_mode.get()
        difficulty   = selected_diff.get()
        player2_name = (p2_entry.get().strip() or "Player 2") if game_mode=="2player" else "Computer"
        show_game_screen()

    start_btn = tk.Button(card, text="  ⚔   START BATTLE  ",
                          font=("Consolas",13,"bold"),
                          bg=T["ACC"], fg=T["BG"],
                          activebackground=T["MID"], activeforeground=T["BG"],
                          relief="flat", bd=0, padx=30, pady=13,
                          cursor="hand2", command=start_game)
    start_btn.grid(row=5, column=0, pady=(28,0))
    start_btn.bind("<Enter>", lambda e: start_btn.config(bg=T["GRN"]))
    start_btn.bind("<Leave>", lambda e: start_btn.config(bg=T["ACC"]))


# ══════════════════════════════════════════
#  SETTINGS SCREEN
# ══════════════════════════════════════════
def show_settings():
    clear_window()
    root.unbind("<Key>")

    topbar = tk.Frame(root, bg=T["TOPBAR"], pady=10)
    topbar.pack(fill="x")
    mk_topbtn(topbar, "← Back", show_setup_screen).pack(side="left", padx=12)
    tk.Label(topbar, text="⚙  SETTINGS", font=("Consolas",15,"bold"),
             bg=T["TOPBAR"], fg=T["TEXT"]).pack(side="left", padx=8)

    outer = tk.Frame(root, bg=T["BG"])
    outer.place(relx=0.5, rely=0.52, anchor="center")

    card = tk.Frame(outer, bg=T["CARD"], padx=48, pady=36)
    card.pack()

    lbl_styled(card, "🎨  Theme", T["ACC"]).pack(anchor="w", pady=(0,8))
    tf = tk.Frame(card, bg=T["CARD"]); tf.pack(anchor="w", pady=(0,20))
    def sel_theme(name, btn):
        apply_theme(name)
        show_settings()

    for tname in THEMES:
        b = tk.Button(tf, text=tname, font=("Consolas",10,"bold"),
                      bg=T["BTN"] if tname!=current_theme_name else T["ACC"],
                      fg=T["BG"] if tname==current_theme_name else T["MID"],
                      relief="flat", bd=0, padx=14, pady=8, cursor="hand2")
        b.config(command=lambda n=tname, btn=b: sel_theme(n, btn))
        b.pack(side="left", padx=(0,8))

    tk.Frame(card, bg=T["DIM"], height=1).pack(fill="x", pady=(0,18))

    lbl_styled(card, "🎵  Music", T["ACC"]).pack(anchor="w", pady=(0,8))
    sf = tk.Frame(card, bg=T["CARD"]); sf.pack(anchor="w", pady=(0,6))

    music_var = tk.BooleanVar(value=music_on)
    sfx_var   = tk.BooleanVar(value=sfx_on)

    def toggle_mus():
        global music_on
        music_on = music_var.get()
        if music_on: play_music()
        else: stop_music()

    def toggle_sfx():
        global sfx_on
        sfx_on = sfx_var.get()

    styled_check(sf, "Background Music", music_var, toggle_mus).pack(side="left", padx=(0,20))
    styled_check(sf, "Sound Effects",    sfx_var,   toggle_sfx).pack(side="left")

    tk.Label(card, text="Volume", font=("Consolas",10,"bold"),
             bg=T["CARD"], fg=T["MID"]).pack(anchor="w", pady=(12,4))
    vol_slider = tk.Scale(card, from_=0, to=100, orient="horizontal",
                          command=lambda v: set_volume(int(v)/100),
                          bg=T["CARD"], fg=T["TEXT"], highlightthickness=0,
                          troughcolor=T["BTN"], activebackground=T["ACC"],
                          sliderrelief="flat", length=260)
    vol_slider.set(int(volume_val*100))
    vol_slider.pack(anchor="w", pady=(0,20))

    tk.Frame(card, bg=T["DIM"], height=1).pack(fill="x", pady=(0,18))

    lbl_styled(card, "⌨  Keyboard Controls", T["ACC"]).pack(anchor="w", pady=(0,8))
    hints = tk.Frame(card, bg=T["BTN"], padx=16, pady=12)
    hints.pack(anchor="w")
    for line in ["7  8  9    →  Top row",
                 "4  5  6    →  Middle row",
                 "1  2  3    →  Bottom row"]:
        tk.Label(hints, text=line, font=("Consolas",11),
                 bg=T["BTN"], fg=T["TEXT"]).pack(anchor="w", pady=1)


# ══════════════════════════════════════════
#  DASHBOARD – PLAYER SELECT
# ══════════════════════════════════════════
def show_dashboard_select():
    clear_window()
    root.unbind("<Key>")

    topbar = tk.Frame(root, bg=T["TOPBAR"], pady=10)
    topbar.pack(fill="x")
    mk_topbtn(topbar, "← Back", show_setup_screen).pack(side="left", padx=12)
    tk.Label(topbar, text="📊  PLAYER DASHBOARD", font=("Consolas",15,"bold"),
             bg=T["TOPBAR"], fg=T["TEXT"]).pack(side="left", padx=8)

    outer = tk.Frame(root, bg=T["BG"])
    outer.place(relx=0.5, rely=0.5, anchor="center")

    tk.Label(outer, text="Select a Player to View Stats",
             font=("Consolas",16,"bold"), bg=T["BG"], fg=T["TEXT"]).pack(pady=(0,6))
    tk.Label(outer, text="All-time stats saved locally on your device",
             font=("Consolas",10), bg=T["BG"], fg=T["DIM"]).pack(pady=(0,22))

    card = tk.Frame(outer, bg=T["CARD"], padx=40, pady=30)
    card.pack()

    if not all_data:
        tk.Label(card, text="No player data yet.\nPlay some games first! 🎮",
                 font=("Consolas",13), bg=T["CARD"], fg=T["DIM"],
                 justify="center").pack(pady=20)
    else:
        tk.Label(card, text="Known Players:", font=("Consolas",11,"bold"),
                 bg=T["CARD"], fg=T["MID"]).pack(anchor="w", pady=(0,10))
        for pname in all_data:
            pd = all_data[pname]
            total = pd["wins"] + pd["losses"] + pd["draws"]
            wr    = f"{int(pd['wins']/total*100)}% WR" if total else "0 games"
            row   = tk.Frame(card, bg=T["BTN"], padx=16, pady=10)
            row.pack(fill="x", pady=3)
            tk.Label(row, text=f"👤  {pname}", font=("Consolas",12,"bold"),
                     bg=T["BTN"], fg=T["TEXT"]).pack(side="left")
            tk.Label(row, text=f"{total} games  ·  {wr}",
                     font=("Consolas",10), bg=T["BTN"], fg=T["DIM"]).pack(side="left", padx=14)
            n = pname
            btn = tk.Button(row, text="View →", font=("Consolas",10,"bold"),
                            bg=T["ACC"], fg=T["BG"], relief="flat", bd=0,
                            padx=10, pady=4, cursor="hand2",
                            command=lambda name=n: show_dashboard(name))
            btn.pack(side="right")

    lbl_styled(card, "Or enter a name:", T["DIM"]).pack(anchor="w", pady=(16,4))
    ef = tk.Frame(card, bg=T["CARD"]); ef.pack(fill="x")
    entry = styled_entry(ef, "Player name...")
    entry.pack(side="left", fill="x", expand=True, ipady=7)
    tk.Button(ef, text="Go", font=("Consolas",11,"bold"),
              bg=T["ACC"], fg=T["BG"], relief="flat", bd=0,
              padx=14, pady=4, cursor="hand2",
              command=lambda: show_dashboard(entry.get().strip() or "Unknown")).pack(side="left", padx=(8,0))


# ══════════════════════════════════════════
#  DASHBOARD – PLAYER STATS
# ══════════════════════════════════════════
def show_dashboard(name):
    clear_window()
    root.unbind("<Key>")

    topbar = tk.Frame(root, bg=T["TOPBAR"], pady=10)
    topbar.pack(fill="x")
    mk_topbtn(topbar, "← Back", show_dashboard_select).pack(side="left", padx=12)
    tk.Label(topbar, text=f"📊  {name}'s Dashboard", font=("Consolas",14,"bold"),
             bg=T["TOPBAR"], fg=T["TEXT"]).pack(side="left", padx=8)
    mk_topbtn(topbar, "⚙ Settings", show_settings).pack(side="right", padx=12)

    pd = get_player_data(name)
    total  = pd["wins"] + pd["losses"] + pd["draws"]

    main = tk.Frame(root, bg=T["BG"])
    main.pack(fill="both", expand=True, padx=24, pady=20)
    main.columnconfigure(0, weight=1)
    main.columnconfigure(1, weight=1)
    main.rowconfigure(1, weight=1)

    header = tk.Frame(main, bg=T["CARD"], padx=24, pady=18)
    header.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0,16))

    tk.Label(header, text="👤", font=("Arial",36),
             bg=T["CARD"]).pack(side="left", padx=(0,16))
    info = tk.Frame(header, bg=T["CARD"]); info.pack(side="left")
    tk.Label(info, text=name, font=("Consolas",22,"bold"),
             bg=T["CARD"], fg=T["TEXT"]).pack(anchor="w")
    rank = get_rank(pd["wins"], total)
    tk.Label(info, text=rank, font=("Consolas",12),
             bg=T["CARD"], fg=T["YLW"]).pack(anchor="w")
    tk.Label(info, text=f"Total games played: {total}",
             font=("Consolas",10), bg=T["CARD"], fg=T["DIM"]).pack(anchor="w")

    ring_cv = tk.Canvas(header, width=90, height=90, bg=T["CARD"],
                        highlightthickness=0)
    ring_cv.pack(side="right", padx=10)
    draw_ring(ring_cv, pd["wins"], pd["draws"], pd["losses"], total)

    stats_row = tk.Frame(main, bg=T["BG"])
    stats_row.grid(row=1, column=0, sticky="nsew", padx=(0,12))

    for label, val, col in [
        ("🏆  Wins",   pd["wins"],   T["GRN"]),
        ("💀  Losses", pd["losses"], T["RED"]),
        ("🤝  Draws",  pd["draws"],  T["YLW"]),
    ]:
        f = tk.Frame(stats_row, bg=T["CARD"], padx=20, pady=18)
        f.pack(fill="x", pady=5)
        tk.Label(f, text=label, font=("Consolas",11,"bold"),
                 bg=T["CARD"], fg=T["MID"]).pack(anchor="w")
        tk.Label(f, text=str(val), font=("Consolas",32,"bold"),
                 bg=T["CARD"], fg=col).pack(anchor="w")

    wr_pct = int(pd["wins"]/total*100) if total else 0
    f2 = tk.Frame(stats_row, bg=T["CARD"], padx=20, pady=18)
    f2.pack(fill="x", pady=5)
    tk.Label(f2, text="📈  Win Rate", font=("Consolas",11,"bold"),
             bg=T["CARD"], fg=T["MID"]).pack(anchor="w")
    tk.Label(f2, text=f"{wr_pct}%", font=("Consolas",32,"bold"),
             bg=T["CARD"], fg=T["ACC"]).pack(anchor="w")

    hist_frame = tk.Frame(main, bg=T["CARD"], padx=20, pady=16)
    hist_frame.grid(row=1, column=1, sticky="nsew")
    tk.Label(hist_frame, text="RECENT MATCHES", font=("Consolas",11,"bold"),
             bg=T["CARD"], fg=T["DIM"]).pack(anchor="w", pady=(0,10))

    if not pd["history"]:
        tk.Label(hist_frame, text="No matches yet",
                 font=("Consolas",11), bg=T["CARD"], fg=T["DIM"]).pack()
    else:
        for h in reversed(pd["history"][-12:]):
            row = tk.Frame(hist_frame, bg=T["BTN"], padx=10, pady=6)
            row.pack(fill="x", pady=2)
            rcol = {"Win":T["GRN"],"Loss":T["RED"],"Draw":T["YLW"]}[h["result"]]
            icon = {"Win":"🏆","Loss":"💀","Draw":"🤝"}[h["result"]]
            tk.Label(row, text=f"{icon} {h['result']}", font=("Consolas",10,"bold"),
                     bg=T["BTN"], fg=rcol, width=9, anchor="w").pack(side="left")
            tk.Label(row, text=f"vs  {h['vs']}", font=("Consolas",10),
                     bg=T["BTN"], fg=T["TEXT"]).pack(side="left", padx=8)
            tk.Label(row, text=h["time"], font=("Consolas",9),
                     bg=T["BTN"], fg=T["DIM"]).pack(side="right")


def get_rank(wins, total):
    if total == 0:      return "🌱 Rookie"
    wr = wins/total
    if wins >= 50:      return "👑 Legend"
    if wins >= 25:      return "💎 Diamond"
    if wins >= 10:      return "🥇 Gold"
    if wr >= 0.6:       return "🥈 Silver"
    return              "🥉 Bronze"

def draw_ring(canvas, wins, draws, losses, total):
    x, y, r = 45, 45, 36
    canvas.create_oval(x-r, y-r, x+r, y+r, outline=T["BTN"], width=8)
    if total == 0:
        canvas.create_text(x, y, text="—", fill=T["DIM"], font=("Consolas",14,"bold"))
        return
    import math
    start = -90
    for val, col in [(wins,T["GRN"]),(draws,T["YLW"]),(losses,T["RED"])]:
        extent = (val/total)*360
        if extent > 0:
            canvas.create_arc(x-r, y-r, x+r, y+r,
                              start=start, extent=extent,
                              outline=col, width=8, style="arc")
            start += extent
    wr = int(wins/total*100)
    canvas.create_text(x, y, text=f"{wr}%", fill=T["TEXT"],
                       font=("Consolas",13,"bold"))


# ══════════════════════════════════════════
#  SCREEN 2 – GAME
# ══════════════════════════════════════════
def show_game_screen():
    global board, current_turn
    clear_window()
    buttons.clear()
    board[:] = [""] * 9
    current_turn = "X"
    score["X"] = 0; score["O"] = 0; score["Draw"] = 0
    game_history.clear()
    build_game_ui()

def build_game_ui():
    # ── Top bar ──
    topbar = tk.Frame(root, bg=T["TOPBAR"], pady=8)
    topbar.pack(fill="x", side="top")

    mk_topbtn(topbar, "← Setup", show_setup_screen).pack(side="left", padx=12)
    tk.Label(topbar, text="⚔  BATTLE ARENA", font=("Consolas",15,"bold"),
             bg=T["TOPBAR"], fg=T["TEXT"]).pack(side="left", padx=8)

    if game_mode == "computer":
        dcol = {"easy":T["GRN"],"medium":T["YLW"],"hard":T["RED"]}[difficulty]
        tk.Label(topbar, text=f"  {difficulty.upper()}  ",
                 font=("Consolas",9,"bold"), bg=dcol, fg=T["BG"]).pack(side="left", padx=6)

    sub = f"{player1_name}  ⚔  {'Computer' if game_mode=='computer' else player2_name}"
    tk.Label(topbar, text=sub, font=("Consolas",11), bg=T["TOPBAR"], fg=T["DIM"]).pack(side="left", padx=10)

    right_top = tk.Frame(topbar, bg=T["TOPBAR"]); right_top.pack(side="right", padx=12)
    mk_topbtn(right_top, "📊 Dashboard", show_dashboard_select).pack(side="left", padx=4)
    mk_topbtn(right_top, "⚙ Settings",  show_settings).pack(side="left", padx=4)

    def mus_toggle():
        toggle_music()
        mus_btn.config(text="🔊 Music ON" if music_on else "🔇 Music OFF")
    mus_btn = tk.Button(right_top,
                        text="🔊 Music ON" if music_on else "🔇 Music OFF",
                        font=("Consolas",9,"bold"),
                        bg=T["BTN"], fg=T["MID"],
                        relief="flat", bd=0, padx=10, pady=4,
                        cursor="hand2", command=mus_toggle)
    mus_btn.pack(side="left", padx=4)

    # ── Main area ──
    main = tk.Frame(root, bg=T["BG"])
    main.pack(fill="both", expand=True)
    main.columnconfigure(0, weight=3)
    main.columnconfigure(1, weight=2)
    main.rowconfigure(0, weight=1)

    # ── LEFT: Board ──
    left = tk.Frame(main, bg=T["BG"])
    left.grid(row=0, column=0, sticky="nsew", padx=(24,10), pady=20)
    left.rowconfigure(1, weight=1)
    left.columnconfigure(0, weight=1)

    global status_label
    status_label = tk.Label(left, font=("Consolas",15,"bold"),
                            bg=T["BG"], fg=T["ACC"], anchor="center")
    status_label.grid(row=0, column=0, pady=(0,14), sticky="ew")
    update_status_label()

    global game_frame
    game_frame = tk.Frame(left, bg=T["BG"])
    game_frame.grid(row=1, column=0)

    for i in range(9):
        btn = tk.Button(
            game_frame, text="",
            font=("Consolas",32,"bold"),
            width=4, height=2,
            bg=T["BTN"], fg=T["TEXT"],
            activebackground=T["BTN_HOV"],
            activeforeground=T["TEXT"],
            relief="flat", bd=0, cursor="hand2",
            command=lambda i=i: on_cell_click(i)
        )
        btn.grid(row=i//3, column=i%3, padx=6, pady=6)
        def make_hover(b, idx):
            b.bind("<Enter>", lambda e, b=b, i=idx: b.config(bg=T["BTN_HOV"]) if board[i]=="" else None)
            b.bind("<Leave>", lambda e, b=b, i=idx: b.config(bg=T["BTN"] if board[i]=="" else b.cget("bg")))
        make_hover(btn, i)
        buttons.append(btn)

    # ── NEW GAME button — placed prominently BELOW the board ──
    new_game_btn = tk.Button(
        left,
        text="🔄  NEW GAME",
        font=("Consolas", 12, "bold"),
        bg=T["GRN"], fg=T["BG"],
        activebackground=T["ACC"], activeforeground=T["BG"],
        relief="flat", bd=0, padx=28, pady=10,
        cursor="hand2", command=reset_board
    )
    new_game_btn.grid(row=2, column=0, pady=(16, 0))
    new_game_btn.bind("<Enter>", lambda e: new_game_btn.config(bg=T["ACC"]))
    new_game_btn.bind("<Leave>", lambda e: new_game_btn.config(bg=T["GRN"]))

    tk.Label(left, text="⌨  Numpad: 7 8 9 / 4 5 6 / 1 2 3",
             font=("Consolas",9), bg=T["BG"], fg=T["DIM"]).grid(row=3, column=0, pady=(8,0))

    # ── RIGHT: Dashboard ──
    right = tk.Frame(main, bg=T["CARD"])
    right.grid(row=0, column=1, sticky="nsew", padx=(10,24), pady=20)
    right.columnconfigure(0, weight=1)

    tk.Label(right, text="SCOREBOARD", font=("Consolas",10,"bold"),
             bg=T["CARD"], fg=T["DIM"]).pack(pady=(16,8))
    score_row = tk.Frame(right, bg=T["CARD"]); score_row.pack(fill="x", padx=14)

    global score_x_lbl, score_d_lbl, score_o_lbl
    p2s = "CPU" if game_mode=="computer" else player2_name[:7]
    score_x_lbl = score_box(score_row, player1_name[:7], T["ACC"])
    score_d_lbl = score_box(score_row, "DRAW",           T["YLW"])
    score_o_lbl = score_box(score_row, p2s,              T["RED"])

    tk.Label(right, text="WIN RATE", font=("Consolas",9,"bold"),
             bg=T["CARD"], fg=T["DIM"]).pack(pady=(18,6))
    global wr_canvas
    wr_canvas = tk.Canvas(right, height=22, bg=T["CARD"], highlightthickness=0)
    wr_canvas.pack(fill="x", padx=14)
    global wr_labels_frame
    wr_labels_frame = tk.Frame(right, bg=T["CARD"])
    wr_labels_frame.pack(fill="x", padx=14)
    draw_winrate_bar()

    tk.Frame(right, bg=T["MID"], height=1).pack(fill="x", padx=14, pady=(16,0))

    tk.Label(right, text="MATCH HISTORY", font=("Consolas",9,"bold"),
             bg=T["CARD"], fg=T["DIM"]).pack(pady=(10,6))
    global history_inner
    history_inner = tk.Frame(right, bg=T["CARD"])
    history_inner.pack(fill="both", expand=True, padx=14)
    update_history_display()

    tk.Frame(right, bg=T["MID"], height=1).pack(fill="x", padx=14, pady=(8,0))

    global stats_frame
    stats_frame = tk.Frame(right, bg=T["CARD"])
    stats_frame.pack(fill="x", padx=14, pady=(10,16))
    update_stats()

    root.bind("<Key>", on_key_press)


# ─────────────────────────────────────────
# UI HELPERS
# ─────────────────────────────────────────
def mk_topbtn(parent, text, cmd):
    btn = tk.Button(parent, text=text, font=("Consolas",9,"bold"),
                    bg=T["BTN"], fg=T["MID"], relief="flat", bd=0,
                    padx=10, pady=5, cursor="hand2", command=cmd)
    btn.bind("<Enter>", lambda e: btn.config(fg=T["TEXT"]))
    btn.bind("<Leave>", lambda e: btn.config(fg=T["MID"]))
    return btn

def lbl_styled(parent, text, color):
    return tk.Label(parent, text=text, font=("Consolas",11,"bold"),
                    bg=parent.cget("bg"), fg=color)

def styled_entry(parent, placeholder=""):
    e = tk.Entry(parent, font=("Consolas",13),
                 bg=T["BTN"], fg=T["TEXT"],
                 insertbackground=T["TEXT"],
                 relief="flat", bd=0, width=24)
    e.insert(0, placeholder)
    e.bind("<FocusIn>",  lambda ev: e.delete(0,"end") if e.get()==placeholder else None)
    e.bind("<FocusOut>", lambda ev: e.insert(0,placeholder) if e.get()=="" else None)
    return e

def styled_check(parent, text, var, cmd):
    return tk.Checkbutton(parent, text=text, variable=var,
                          font=("Consolas",11), bg=parent.cget("bg"),
                          fg=T["TEXT"], selectcolor=T["BTN"],
                          activebackground=parent.cget("bg"),
                          activeforeground=T["ACC"],
                          command=cmd)

def score_box(parent, label, color):
    f = tk.Frame(parent, bg=T["BG"], padx=10, pady=10)
    f.pack(side="left", expand=True, fill="both", padx=3)
    tk.Label(f, text=label, font=("Consolas",8,"bold"),
             bg=T["BG"], fg=T["DIM"]).pack()
    lbl = tk.Label(f, text="0", font=("Consolas",26,"bold"),
                   bg=T["BG"], fg=color)
    lbl.pack()
    return lbl


# ─────────────────────────────────────────
# WIN RATE BAR
# ─────────────────────────────────────────
def draw_winrate_bar():
    wr_canvas.update_idletasks()
    W = wr_canvas.winfo_width() or 200
    total = score["X"] + score["O"] + score["Draw"]
    wr_canvas.delete("all")
    for w in wr_labels_frame.winfo_children(): w.destroy()

    if total == 0:
        wr_canvas.create_rectangle(0,0,W,22, fill=T["BTN"], outline="")
        tk.Label(wr_labels_frame, text="No games yet", font=("Consolas",9),
                 bg=T["CARD"], fg=T["DIM"]).pack()
        return

    px = int(W * score["X"] / total)
    pd = int(W * score["Draw"] / total)
    po = W - px - pd
    x = 0
    if px>0: wr_canvas.create_rectangle(x,0,x+px,22,fill=T["ACC"],outline=""); x+=px
    if pd>0: wr_canvas.create_rectangle(x,0,x+pd,22,fill=T["YLW"],outline=""); x+=pd
    if po>0: wr_canvas.create_rectangle(x,0,x+po,22,fill=T["RED"],outline="")

    p1pct = round(score["X"]/total*100)
    drpct = round(score["Draw"]/total*100)
    p2pct = 100-p1pct-drpct
    p2n   = "CPU" if game_mode=="computer" else player2_name[:6]
    lf = tk.Frame(wr_labels_frame, bg=T["CARD"]); lf.pack(fill="x")
    tk.Label(lf,text=f"● {player1_name[:8]}: {p1pct}%",font=("Consolas",9),bg=T["CARD"],fg=T["ACC"]).pack(side="left",padx=(0,8))
    tk.Label(lf,text=f"● Draw: {drpct}%",font=("Consolas",9),bg=T["CARD"],fg=T["YLW"]).pack(side="left",padx=(0,8))
    tk.Label(lf,text=f"● {p2n}: {p2pct}%",font=("Consolas",9),bg=T["CARD"],fg=T["RED"]).pack(side="left")


# ─────────────────────────────────────────
# STATS
# ─────────────────────────────────────────
def update_stats():
    for w in stats_frame.winfo_children(): w.destroy()
    total  = score["X"] + score["O"] + score["Draw"]
    streak = calc_streak()
    for label, val in [("GAMES", str(total)), ("STREAK", streak)]:
        f = tk.Frame(stats_frame, bg=T["BG"], padx=10, pady=6)
        f.pack(side="left", expand=True, fill="both", padx=3)
        tk.Label(f, text=label, font=("Consolas",8), bg=T["BG"], fg=T["DIM"]).pack()
        tk.Label(f, text=val, font=("Consolas",14,"bold"), bg=T["BG"], fg=T["TEXT"]).pack()

def calc_streak():
    if not game_history: return "—"
    streak_name = game_history[-1]["winner"]
    count = 0
    for h in reversed(game_history):
        if h["winner"] == streak_name: count += 1
        else: break
    if streak_name == "Draw": return f"🤝 ×{count}"
    tag = player1_name[:5] if streak_name==player1_name else ("CPU" if game_mode=="computer" else player2_name[:5])
    return f"🔥 {tag} ×{count}"


# ─────────────────────────────────────────
# HISTORY
# ─────────────────────────────────────────
def update_history_display():
    for w in history_inner.winfo_children(): w.destroy()
    if not game_history:
        tk.Label(history_inner, text="No matches yet...",
                 font=("Consolas",10), bg=T["CARD"], fg=T["DIM"]).pack(anchor="w")
        return
    for i, h in enumerate(reversed(game_history)):
        w = h["winner"]
        if w == "Draw":    color, icon = T["YLW"], "🤝"
        elif w == player1_name: color, icon = T["GRN"], "🏆"
        else:               color, icon = T["RED"], "💻" if game_mode=="computer" else "🎮"
        row = tk.Frame(history_inner, bg=T["BG"] if i%2==0 else T["CARD"])
        row.pack(fill="x", pady=1)
        tk.Label(row, text=f" #{len(game_history)-i}", font=("Consolas",9),
                 bg=row["bg"], fg=T["DIM"], width=4).pack(side="left")
        tk.Label(row, text=f"{icon} {w}", font=("Consolas",10,"bold"),
                 bg=row["bg"], fg=color).pack(side="left", padx=4)
        tk.Label(row, text=h["time"], font=("Consolas",8),
                 bg=row["bg"], fg=T["DIM"]).pack(side="right", padx=6)

def add_history(winner_name):
    game_history.append({
        "winner": winner_name,
        "time":   datetime.now().strftime("%H:%M"),
    })
    if len(game_history) > 10:
        game_history.pop(0)
    update_history_display()
    draw_winrate_bar()
    update_stats()


# ─────────────────────────────────────────
# SCORES
# ─────────────────────────────────────────
def refresh_scores():
    score_x_lbl.config(text=str(score["X"]))
    score_o_lbl.config(text=str(score["O"]))
    score_d_lbl.config(text=str(score["Draw"]))

def update_status_label():
    name  = player1_name if current_turn=="X" else (player2_name if game_mode=="2player" else "Computer")
    color = T["ACC"] if current_turn=="X" else T["RED"]
    mark  = "X" if current_turn=="X" else "O"
    status_label.config(text=f"  {name}'s Turn  ({mark})  ", fg=color)


# ─────────────────────────────────────────
# BOARD LOGIC
# ─────────────────────────────────────────
def check_winner(player):
    for combo in winning_combinations:
        if all(board[pos]==player for pos in combo):
            return combo
    return None

def is_draw():
    return "" not in board

def disable_board():
    for btn in buttons: btn.config(state="disabled")

def reset_board():
    global board, current_turn
    board[:] = [""] * 9
    current_turn = "X"
    for btn in buttons:
        btn.config(text="", state="normal", bg=T["BTN"], fg=T["TEXT"])
    update_status_label()


# ─────────────────────────────────────────
# MOVES
# ─────────────────────────────────────────
def on_cell_click(index):
    if board[index] != "": return
    if game_mode == "computer" and current_turn == "O": return
    play_sfx_click()
    make_move(index, current_turn)

def show_result_popup(title, message):
    """Custom popup with New Game button built in."""
    popup = tk.Toplevel(root)
    popup.title(title)
    popup.geometry("340x200")
    popup.resizable(False, False)
    popup.configure(bg=T["CARD"])
    popup.grab_set()

    # Center on parent
    popup.transient(root)
    root.update_idletasks()
    px = root.winfo_x() + root.winfo_width()//2 - 170
    py = root.winfo_y() + root.winfo_height()//2 - 100
    popup.geometry(f"+{px}+{py}")

    tk.Label(popup, text=title, font=("Consolas", 14, "bold"),
             bg=T["CARD"], fg=T["ACC"]).pack(pady=(20, 6))
    tk.Label(popup, text=message, font=("Consolas", 11),
             bg=T["CARD"], fg=T["TEXT"], justify="center").pack(pady=(0, 20))

    btn_row = tk.Frame(popup, bg=T["CARD"])
    btn_row.pack(pady=(0, 18))

    def do_new_game():
        popup.destroy()
        reset_board()

    def do_close():
        popup.destroy()

    ng_btn = tk.Button(btn_row, text="🔄  New Game",
                       font=("Consolas", 11, "bold"),
                       bg=T["GRN"], fg=T["BG"],
                       relief="flat", bd=0, padx=18, pady=8,
                       cursor="hand2", command=do_new_game)
    ng_btn.pack(side="left", padx=(0, 10))
    ng_btn.bind("<Enter>", lambda e: ng_btn.config(bg=T["ACC"]))
    ng_btn.bind("<Leave>", lambda e: ng_btn.config(bg=T["GRN"]))

    close_btn = tk.Button(btn_row, text="✕  Close",
                          font=("Consolas", 11, "bold"),
                          bg=T["BTN"], fg=T["MID"],
                          relief="flat", bd=0, padx=18, pady=8,
                          cursor="hand2", command=do_close)
    close_btn.pack(side="left")
    close_btn.bind("<Enter>", lambda e: close_btn.config(fg=T["TEXT"]))
    close_btn.bind("<Leave>", lambda e: close_btn.config(fg=T["MID"]))


def make_move(index, player):
    global current_turn
    cmap = {"X": T["ACC"], "O": T["RED"]}
    bmap = {"X": "#1a1a3a", "O": "#2a1a2a"}

    board[index] = player
    buttons[index].config(text=player, state="disabled",
                          fg=cmap[player], bg=bmap[player])

    combo = check_winner(player)
    if combo:
        wname = player1_name if player=="X" else (player2_name if game_mode=="2player" else "Computer")
        score[player] += 1
        refresh_scores()
        record_result(player1_name,
                      player2_name if game_mode=="2player" else "Computer",
                      wname)
        add_history(wname)
        # Update leaderboard
        loser = player2_name if player=="X" else player1_name
        if wname != "Computer":
            update_leaderboard(wname, loser, datetime.now().strftime("%d %b %H:%M"))

        status_label.config(text=f"  🏆  {wname} Wins!  ", fg=cmap[player])
        play_sfx_win()
        flash_winning_cells(combo)
        congrats = "🎉 Congratulations!\n" if player=="X" else ""
        root.after(600, lambda: show_result_popup(
            "Game Over",
            f"{congrats}{wname} Wins!\n\nPlay another round?"
        ))
        disable_board()
        return

    if is_draw():
        score["Draw"] += 1
        refresh_scores()
        record_result(player1_name,
                      player2_name if game_mode=="2player" else "Computer",
                      "Draw")
        add_history("Draw")
        status_label.config(text="  🤝  It's a Draw!  ", fg=T["YLW"])
        show_result_popup("Game Over", "It's a Draw! 🤝\n\nPlay another round?")
        return

    current_turn = "O" if player=="X" else "X"
    update_status_label()

    if game_mode=="computer" and current_turn=="O":
        status_label.config(text="  🤖  Computer Thinking...  ", fg=T["DIM"])
        root.after(500, do_computer_move)


# ─────────────────────────────────────────
# AI
# ─────────────────────────────────────────
def get_empty(): return [i for i in range(9) if board[i]==""]

def check_board_winner(b, p):
    for c in winning_combinations:
        if all(b[i]==p for i in c): return True
    return False

def minimax(b, is_max, depth, alpha, beta):
    if check_board_winner(b,"O"): return 10-depth
    if check_board_winner(b,"X"): return depth-10
    if "" not in b: return 0
    if is_max:
        best=-100
        for i in range(9):
            if b[i]=="":
                b[i]="O"; best=max(best,minimax(b,False,depth+1,alpha,beta)); b[i]=""
                alpha=max(alpha,best)
                if beta<=alpha: break
        return best
    else:
        best=100
        for i in range(9):
            if b[i]=="":
                b[i]="X"; best=min(best,minimax(b,True,depth+1,alpha,beta)); b[i]=""
                beta=min(beta,best)
                if beta<=alpha: break
        return best

def best_move_hard():
    bv,bi=-100,-1; tmp=board[:]
    for i in range(9):
        if tmp[i]=="":
            tmp[i]="O"; v=minimax(tmp,False,0,-100,100); tmp[i]=""
            if v>bv: bv=v; bi=i
    return bi

def best_move_medium():
    for i in get_empty():
        board[i]="O"
        if check_winner("O"): board[i]=""; return i
        board[i]=""
    for i in get_empty():
        board[i]="X"
        if check_winner("X"): board[i]=""; return i
        board[i]=""
    return random.choice(get_empty())

def do_computer_move():
    e = get_empty()
    if not e: return
    if difficulty=="easy":    move=random.choice(e)
    elif difficulty=="medium": move=best_move_medium()
    else:                      move=best_move_hard()
    make_move(move,"O")


# ─────────────────────────────────────────
# KEYBOARD
# ─────────────────────────────────────────
def on_key_press(event):
    if event.char in NUMPAD_MAP:
        on_cell_click(NUMPAD_MAP[event.char])


# ─────────────────────────────────────────
# LAUNCH
# ─────────────────────────────────────────
show_splash()
root.mainloop()











