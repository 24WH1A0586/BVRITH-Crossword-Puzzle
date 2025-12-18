import tkinter as tk
from tkinter import ttk
import time
import os
import pygame
import random
import math
from PIL import Image, ImageTk

# --- Constants for Sound Files ---
BACKGROUND_MUSIC_FILE = "background.wav"
CLICK_SOUND_FILE = "click.wav"
CORRECT_SOUND_FILE = "correct.wav"
INCORRECT_SOUND_FILE = "incorrect.wav"
WIN_SOUND_FILE = "win.wav"
HINT_SOUND_FILE = "hint.wav"

# --- Constants for GIF Files ---
SHAKE_GIF_FILE = "shaking_console.gif"
BOOK_PAGES_GIF_FILE = "book_pages.gif" # New GIF file for instructions

# --- NEW: Constant for Exit Icon File ---
EXIT_ICON_FILE = "exit_icon.jpg" # <--- IMPORTANT: Change this to your actual JPG file name!

# --- NEW: Constants for Background Image Files (Specific to each page) ---
START_PAGE_BACKGROUND_IMAGE_FILE = "start_background.jpg" # <--- IMPORTANT: Place your Start Page background image here and update the filename!
LEVELS_PAGE_BACKGROUND_IMAGE_FILE = "level_background.jpg" # <--- IMPORTANT: Place your Levels Page background image here and update the filename!

THEMES_BY_LEVEL = {
    "Level 1": {
        "background_image_file": "theme1_bg.jpg", # Example background for Level 1
        "main_bg_color": "#e0f2f7",  # Light blue/cyan
        "grid_bg_color": "#ffffff",  # White for grid cells
        "clues_bg_color": "#f0f0f0", # Light gray for clues
        "text_color": "#2c3e50",     # Dark blue/gray for text
        "entry_bg_color": "white",   # White for editable cells
        "blocked_cell_bg_color": "#95a5a6", # Gray for blocked cells
        "hinted_cell_bg_color": "#fff3cd",  # Light orange for hinted cells
        "highlight_color": "#3498db",# Blue for highlights
        "solved_text_color": "green" # Green for solved text
    },
    "Level 2: Famous food in Hyderabad": {
        "background_image_file": "theme2_bg.jpg", # Example background for Level 2
        "main_bg_color": "#f9e79f",  # Light yellow/gold
        "grid_bg_color": "#ffffff",
        "clues_bg_color": "#f0f0f0",
        "text_color": "#623514",     # Brown for text
        "entry_bg_color": "white",
        "blocked_cell_bg_color": "#a0522d", # Sienna for blocked cells
        "hinted_cell_bg_color": "#ffe0b3",  # Lighter orange for hinted cells
        "highlight_color": "#e67e22",# Orange for highlights
        "solved_text_color": "#006400" # Dark green for solved text
    },
    "Level 3: Famous places in Hyderabad": {
        "background_image_file": "theme3_bg.jpg", # Example background for Level 3
        "main_bg_color": "#d5e8d4",  # Light green
        "grid_bg_color": "#ffffff",
        "clues_bg_color": "#f0f0f0",
        "text_color": "#1e8449",     # Dark green for text
        "entry_bg_color": "white",
        "blocked_cell_bg_color": "#5cb85c", # Green for blocked cells
        "hinted_cell_bg_color": "#d4edda",  # Lighter green for hinted cells
        "highlight_color": "#28a745",# Green for highlights
        "solved_text_color": "#004d00" # Even darker green
    }
}



# --- Utility Function for Sound ---
def play_sound(sound_type):
    """Play short, one-shot sound effects using Pygame."""
    try:
        if not pygame.mixer.get_init():
            print("Pygame mixer not initialized. Cannot play sound.")
            try:
                tk._default_root.bell()
            except:
                pass
            return

        sounds = {
            'click': CLICK_SOUND_FILE, 'correct': CORRECT_SOUND_FILE,
            'incorrect': INCORRECT_SOUND_FILE, 'win': WIN_SOUND_FILE,
            'hint': HINT_SOUND_FILE
        }
        sound_file_path = sounds.get(sound_type)
        if sound_file_path and os.path.exists(sound_file_path):
            pygame.mixer.Sound(sound_file_path).play()
        else:
            print(f"Warning: Sound file '{sound_file_path}' not found or invalid sound type '{sound_type}'. Playing default bell.")
            try:
                tk._default_root.bell()
            except:
                pass
    except Exception as e:
        print(f"Error playing sound: {e}. Playing default bell.")
        try:
            tk._default_root.bell()
        except:
            pass

# --- Puzzle Definitions for Levels ---
PUZZLES_BY_LEVEL = {
    "Level 1": {
        "words": [
            (0, 6, "SPORTSCOMPLEX", "down", 1), (3, 0, "SAPPHIRE", "across", 2),
            (2, 1, "FALLINGWATERS", "down", 3), (10, 4, "KALAVEDIKA", "across", 4),
            (13, 1, "RUBY", "across", 5), (6, 3, "VSSC", "across", 6),
            (8, 10, "JADE", "down", 7)
        ],
        "clues": {
            1: "A place or venue for sports or other events.",
            2: "Dedicated place in college focused on training and preparing students for job recruitment drives.",
            3: "Water spectacle that's a sight to see.",
            4: "A cultural venue is a dynamic space where artistic expression, traditions, and community gatherings thrive.",
            5: "A block where treasury of pages (library) is located.",
            6: "A place where students unlock their potential through peer learning.",
            7: "The freshmen block."
        },
        "grid_size": 15
    },
    "Level 2: Famous food in Hyderabad": {
        "words": [
            # Words placed to ensure no conflicting overlaps, with sufficient spacing.
            # Example of an intended intersection (if letters match):
            # BIRYANIBAGARA (0,0 across) has 'A' at (0,7)
            # HALEEM (1,7 down) has 'A' at (2,7) -- this is a planned intersection on 'A'
            (0, 0, "BIRYANIBAGARA", "across", 1), # Length 13
            (0, 15, "IRANI", "down", 2), # Far enough to right
            (5, 0, "QUBANIKAMEETHA", "across", 3), # Length 14
            (5, 10, "DOUBLEKAMEETHA", "down", 4), # D at (5,10), O at (6,10) etc.
            (10, 0, "PATTARCHORAKEBAB", "across", 5), # Length 16
            (10, 15, "HALEEM", "down", 6), # Far enough right
            (15, 0, "NAWABIKHANA", "across", 7), # Length 11
            (15, 10, "SHEERKHURMA", "down", 8) # Far enough right
        ],
        "clues": {
            1: "A fragrant rice dish often paired with spiced meat.",
            2: "Known for its unique chai in Hyderabad.",
            3: "A traditional apricot dessert from Hyderabad.",
            4: "A popular sweet bread pudding, a Hyderabadi dessert.",
            5: "Stone-grilled kebab, a Hyderabadi specialty.",
            6: "A wholesome stew prepared during Ramadan.",
            7: "Regal and rich cuisine, fit for kings.",
            8: "A vermicelli pudding, a festive dessert."
        },
        "grid_size": 20 # Sufficient size for the above layout
    },
    "Level 3: Famous places in Hyderabad": {
        "words": [
            # Words placed to ensure no conflicting overlaps, with sufficient spacing.
            (0, 0, "GOLCONDACASTLE", "across", 1), # 14
            (0, 16, "BIRLAMANDIR", "down", 2), # 11
            (5, 0, "CHOWMOHALLAPALACE", "across", 3), # 18
            (5, 12, "SNOWWORLD", "down", 4), # 9
            (10, 0, "RAMOJIFILMCITY", "across", 5), # 14
            (10, 15, "SALARJUNG", "down", 6), # 9
            (15, 0, "HUSSAINSAGAR", "across", 7), # 12
            (15, 12, "CHARMINAR", "down", 8), # 9
            (20, 0, "FALAKNUMAPALACE", "across", 9) # 15
        ],
        "clues": {
            1: "A historic fort and citadel in Hyderabad.",
            2: "A modern temple built entirely of white marble.",
            3: "A grand palace of the Nizam of Hyderabad.",
            4: "An indoor snow theme park.",
            5: "The world's largest integrated film studio complex.",
            6: "A famous museum housing art and artifacts.",
            7: "A large artificial lake in Hyderabad, shaped like a heart.",
            8: "An iconic monument and mosque in Hyderabad.",
            9: "A magnificent palace now a luxury hotel."
        },
        "grid_size": 25 # Sufficient size for the above layout
    }
}

# --- Custom Dialog Classes for Larger Popups ---
class BaseDialog(tk.Toplevel):
    def __init__(self, parent, title, message, width, height):
        super().__init__(parent)
        self.title(title)
        self.transient(parent); self.grab_set(); self.parent = parent
        px, py, pw, ph = parent.winfo_x(), parent.winfo_y(), parent.winfo_width(), parent.winfo_height()
        self.geometry(f"{width}x{height}+{px + pw // 2 - width // 2}+{py + ph // 2 - height // 2}")
        self.resizable(False, False); self.configure(bg="#34495e")
        tk.Label(self, text=message, font=("Inter", 14), bg="#34495e", fg="#ecf0f1", wraplength=width-40).pack(pady=20, padx=20)
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _on_close(self): pass # To be overridden

class CustomMessageDialog(BaseDialog):
    def __init__(self, parent, title, message, width=400, height=200):
        super().__init__(parent, title, message, width, height)
        self.result = True
        ok_button = tk.Button(self, text="OK", command=self.ok,
                              font=("Inter", 12, "bold"), bg="#27ae60", fg="white",
                              activebackground="#2ecc71", activeforeground="white",
                              relief=tk.RAISED, bd=3, padx=15, pady=5, cursor="hand2")
        ok_button.pack(pady=10)
        ok_button.bind("<Button-1>", lambda e: play_sound('click')) # Included sound bind
        self.wait_window(self)

    def ok(self): self.destroy()
    def _on_close(self): self.destroy() # Allow closing with X button

class CustomConfirmDialog(BaseDialog):
    def __init__(self, parent, title, message, width=400, height=200):
        super().__init__(parent, title, message, width, height)
        self.result = False
        button_frame = tk.Frame(self, bg="#34495e"); button_frame.pack(pady=10)
        yes_button = tk.Button(button_frame, text="Yes", command=self.yes,
                               font=("Inter", 12, "bold"), bg="#27ae60", fg="white",
                               activebackground="#2ecc71", activeforeground="white",
                               relief=tk.RAISED, bd=3, padx=15, pady=5, cursor="hand2")
        yes_button.pack(side=tk.LEFT, padx=10)
        yes_button.bind("<Button-1>", lambda e: play_sound('click')) # Included sound bind
        no_button = tk.Button(button_frame, text="No", command=self.no,
                              font=("Inter", 12, "bold"), bg="#e67e22", fg="white",
                              activebackground="#f39c12", activeforeground="white",
                              relief=tk.RAISED, bd=3, padx=15, pady=5, cursor="hand2")
        no_button.pack(side=tk.RIGHT, padx=10)
        no_button.bind("<Button-1>", lambda e: play_sound('click')) # Included sound bind
        self.wait_window(self)

    def yes(self): self.result = True; self.destroy()
    def no(self): self.result = False; self.destroy()
    def _on_close(self): self.no() # Call no() if window closed by X button

# --- Start Page ---
class StartPage(tk.Frame):
    def __init__(self, master, app_instance):
        super().__init__(master, bg="#ffffff")
        self.master = master
        self.app = app_instance
        self.pack(fill=tk.BOTH, expand=True)

        self.background_image = None
        self.background_photo = None
        self.background_canvas = tk.Canvas(self, bg="#ffffff", highlightthickness=0)
        self.background_canvas.pack(fill=tk.BOTH, expand=True)
        self.background_canvas.bind("<Configure>", self._resize_background)

        # Initialize GIF variables for shaking console
        self.gif_frames = []
        self.gif_frame_index = 0
        self.gif_label = None

        # Initialize GIF variables for book pages
        self.book_gif_frames = []
        self.book_gif_frame_index = 0
        self.book_gif_label = None

        # NEW: Initialize variables for exit icon
        self.exit_icon_image = None
        self.exit_icon_photo = None
        self._load_exit_icon() # NEW: Load the exit icon

        self._load_background_image(START_PAGE_BACKGROUND_IMAGE_FILE) # Load the START page background image
        self._load_gif(SHAKE_GIF_FILE, self.gif_frames, (100, 100)) # Load shake GIF frames
        self._load_gif(BOOK_PAGES_GIF_FILE, self.book_gif_frames, (100, 100)) # Load book pages GIF frames

        self.create_widgets()

        if self.gif_frames:
            self._animate_gif(self.gif_frames, self.gif_label, self.gif_frame_index, 100) # Start shake GIF animation
        if self.book_gif_frames:
            self._animate_gif(self.book_gif_frames, self.book_gif_label, self.book_gif_frame_index, 50, is_book_gif=True) # Start book pages GIF animation

    def _load_background_image(self, image_file_path):
        if os.path.exists(image_file_path):
            try:
                self.background_image = Image.open(image_file_path)
                self.background_photo = ImageTk.PhotoImage(self.background_image)
            except Exception as e:
                print(f"Error loading background image '{image_file_path}': {e}")
                self.background_image = None
                self.background_photo = None
        else:
            print(f"Warning: Background image file '{image_file_path}' not found. Using default background color.")
            self.background_image = None
            self.background_photo = None

    def _resize_background(self, event):
        if self.background_image:
            # Resize image to fit canvas size
            new_width = event.width
            new_height = event.height
            resized_image = self.background_image.resize((new_width, new_height), Image.Resampling.LANCZOS)
            self.background_photo = ImageTk.PhotoImage(resized_image)
            
            # Update canvas background
            self.background_canvas.delete("background")
            self.background_canvas.create_image(0, 0, image=self.background_photo, anchor="nw", tags="background")
            self.background_canvas.tag_lower("background") # Ensure background is behind other elements

    def _load_exit_icon(self):
        """Loads and prepares the exit icon image."""
        if os.path.exists(EXIT_ICON_FILE):
            try:
                self.exit_icon_image = Image.open(EXIT_ICON_FILE)
                self.exit_icon_image.thumbnail((64, 64), Image.Resampling.LANCZOS) # Resize it
                self.exit_icon_photo = ImageTk.PhotoImage(self.exit_icon_image)
            except Exception as e:
                print(f"Error loading exit icon '{EXIT_ICON_FILE}': {e}")
                self.exit_icon_photo = None # Ensure it's None if loading fails
        else:
            print(f"Warning: Exit icon file '{EXIT_ICON_FILE}' not found. Exit button will not have an image.")
            self.exit_icon_photo = None


    def _load_gif(self, file_path, frame_list, max_size):
        """Generic method to load GIF frames into a provided list."""
        if os.path.exists(file_path):
            try:
                gif_image = Image.open(file_path)
                for frame_index in range(gif_image.n_frames):
                    gif_image.seek(frame_index)
                    frame = gif_image.copy()
                    frame.thumbnail(max_size, Image.Resampling.LANCZOS)
                    frame_list.append(ImageTk.PhotoImage(frame))
                
                if not frame_list:
                    print(f"Warning: No frames found in GIF file '{file_path}'.")
            except Exception as e:
                print(f"Error loading GIF '{file_path}': {e}")
        else:
            print(f"Warning: GIF file '{file_path}' not found. Skipping GIF animation.")

    def _animate_gif(self, frames, label, index, delay, is_book_gif=False):
        """Generic method to animate a GIF."""
        if frames and label:
            frame = frames[index]
            label.config(image=frame)
            new_index = (index + 1) % len(frames)
            
            # Pass updated index for the next call
            if is_book_gif:
                self.book_gif_frame_index = new_index
                self.after(delay, lambda: self._animate_gif(frames, label, self.book_gif_frame_index, delay, is_book_gif=True))
            else:
                self.gif_frame_index = new_index
                self.after(delay, lambda: self._animate_gif(frames, label, self.gif_frame_index, delay))

    def create_widgets(self):
        # All widgets now created on the canvas
        tk.Label(self.background_canvas, text="BVRITH Crossword Puzzle", font=("Inter", 32, "bold"), fg="#000000", bg="#2c3e50").pack(pady=50)
        
        button_style = {"font": ("Inter", 18, "bold"), "fg": "white",
                        "activeforeground": "white",
                        "relief": tk.RAISED, "bd": 3, "padx": 20, "pady": 10, "cursor": "hand2"}

        # Container frame for Start Game button and GIF
        # Create these frames on the background_canvas
        start_game_container_frame = tk.Frame(self.background_canvas, bg="#ffffff")
        start_game_container_frame.pack(pady=20) # Pack this container frame

        # Add dummy frames for horizontal centering of content within start_game_container_frame
        left_filler = tk.Frame(start_game_container_frame, bg="#ffffff")
        left_filler.pack(side=tk.LEFT, expand=True, fill=tk.X)

        # Add the GIF label here, BEFORE the start button
        if self.gif_frames:
            self.gif_label = tk.Label(start_game_container_frame, bg="#ffffff")
            self.gif_label.pack(side=tk.LEFT) # Pack to the left of the button

        # Game console symbol added before Start Game
        start_button = tk.Button(start_game_container_frame, text="🎮 Start Game", command=self.start_game, **button_style,
                                 bg="#3498db", activebackground="#5dade2")
        start_button.pack(side=tk.LEFT, padx=(10, 0)) # Pack to the left of the GIF with padding
        start_button.bind("<Button-1>", lambda e: (play_sound('click'), self.app._animate_button_pop(e)))
        start_button.bind("<Enter>", self.app._on_button_enter)
        start_button.bind("<Leave>", self.app._on_button_leave)

        right_filler = tk.Frame(start_game_container_frame, bg="#ffffff")
        right_filler.pack(side=tk.RIGHT, expand=True, fill=tk.X)


        # Container frame for Instructions button and GIF
        instructions_container_frame = tk.Frame(self.background_canvas, bg="#ffffff")
        instructions_container_frame.pack(pady=20) # Pack this container frame

        # Add dummy frames for horizontal centering of content within instructions_container_frame
        left_filler_inst = tk.Frame(instructions_container_frame, bg="#ffffff")
        left_filler_inst.pack(side=tk.LEFT, expand=True, fill=tk.X)

        # Add the BOOK GIF label here, BEFORE the instructions button
        if self.book_gif_frames:
            self.book_gif_label = tk.Label(instructions_container_frame, bg="#ffffff")
            self.book_gif_label.pack(side=tk.LEFT) # Pack to the left of the button

        # Open book symbol added before Instructions
        instructions_button = tk.Button(instructions_container_frame, text="📖 Instructions", command=self.show_instructions, **button_style,
                                       bg="#3498db", activebackground="#5dade2")
        instructions_button.pack(side=tk.LEFT, padx=(10, 0)) # Pack to the left of the GIF with padding
        instructions_button.bind("<Button-1>", lambda e: (play_sound('click'), self.app._animate_button_pop(e)))
        instructions_button.bind("<Enter>", self.app._on_button_enter)
        instructions_button.bind("<Leave>", self.app._on_button_leave)

        right_filler_inst = tk.Frame(instructions_container_frame, bg="#ffffff")
        right_filler_inst.pack(side=tk.RIGHT, expand=True, fill=tk.X)


        # --- MODIFIED: Container for Exit Icon and Button ---
        exit_button_container_frame = tk.Frame(self.background_canvas, bg="#ffffff")
        exit_button_container_frame.pack(pady=20)

        # Add dummy frames for horizontal centering
        left_filler_exit = tk.Frame(exit_button_container_frame, bg="#ffffff")
        left_filler_exit.pack(side=tk.LEFT, expand=True, fill=tk.X)

        # Create a separate label for the exit icon
        if self.exit_icon_photo:
            exit_icon_label = tk.Label(exit_button_container_frame, image=self.exit_icon_photo, bg="#ffffff")
            exit_icon_label.pack(side=tk.LEFT, padx=(0, 5)) # Pack icon to the left, with some right padding

        # Exit Button (without image property, as image is now a separate label)
        exit_button_options = {**button_style, "bg": "#e74c3c", "activebackground": "#ec7063"}
        exit_button = tk.Button(exit_button_container_frame, text="Exit",
                                command=self.master.destroy, **exit_button_options)
        exit_button.pack(side=tk.LEFT, padx=(5, 0)) # Pack button to the left, with some left padding

        right_filler_exit = tk.Frame(exit_button_container_frame, bg="#2c3e50")
        right_filler_exit.pack(side=tk.RIGHT, expand=True, fill=tk.X)
        # --- END MODIFIED SECTION ---

        exit_button.bind("<Button-1>", lambda e: (play_sound('click'), self.app._animate_button_pop(e)))
        exit_button.bind("<Enter>", self.app._on_button_enter)
        exit_button.bind("<Leave>", self.app._on_button_leave)

    def show_instructions(self):
        play_sound('click')
        instructions_text = (
            "Welcome to the Crossword Puzzle!\n\n"
            "1. Click 'Start Game' to choose a level and begin.\n"
            "2. Click on a numbered cell in the grid to select a word.\n"
            "3. The corresponding clue will be displayed at the top right.\n"
            "4. Type your answer. The input will automatically convert to uppercase.\n"
            "5. Use 'Check Answer' to see if your words are correct. Correct words will turn green.\n"
            "6. 'Hint' will reveal a letter in an unsolved cell (3 hints per puzzle).\n"
            "7. 'Clear Grid' removes all your entered letters (hints remain).\n"
            "8. 'Reset Puzzle' clears everything and restarts the current puzzle.\n"
            "9. 'New Game' takes you back to the main menu (this page).\n"
            "10. Solve all words to complete the puzzle!"
        )
        CustomMessageDialog(self.master, "Instructions", instructions_text, width=600, height=450)

    def start_game(self):
        play_sound('click')
        self.destroy()
        self.app.show_level_selection_page()

# --- Level Selection Page ---
class LevelSelectionPage(tk.Frame):
    def __init__(self, master, app_instance):
        super().__init__(master, bg="#2c3e50")
        self.master = master
        self.app = app_instance
        self.pack(fill=tk.BOTH, expand=True)

        self.background_image = None
        self.background_photo = None
        self.background_canvas = tk.Canvas(self, bg="#2c3e50", highlightthickness=0)
        self.background_canvas.pack(fill=tk.BOTH, expand=True)
        self.background_canvas.bind("<Configure>", self._resize_background)
        self._load_background_image(LEVELS_PAGE_BACKGROUND_IMAGE_FILE) # Load the LEVELS page background image

        self.create_widgets()

    def _load_background_image(self, image_file_path):
        if os.path.exists(image_file_path):
            try:
                self.background_image = Image.open(image_file_path)
                self.background_photo = ImageTk.PhotoImage(self.background_image)
            except Exception as e:
                print(f"Error loading background image '{image_file_path}': {e}")
                self.background_image = None
                self.background_photo = None
        else:
            print(f"Warning: Background image file '{image_file_path}' not found. Using default background color.")
            self.background_image = None
            self.background_photo = None

    def _resize_background(self, event):
        if self.background_image:
            new_width = event.width
            new_height = event.height
            resized_image = self.background_image.resize((new_width, new_height), Image.Resampling.LANCZOS)
            self.background_photo = ImageTk.PhotoImage(resized_image)
            
            self.background_canvas.delete("background")
            self.background_canvas.create_image(0, 0, image=self.background_photo, anchor="nw", tags="background")
            self.background_canvas.tag_lower("background")
    def create_widgets(self):
        # All widgets now created on the canvas
        tk.Label(self.background_canvas, text="Select a Level", font=("Inter", 32, "bold"), fg="#ecf0f1", bg="#2c3e50").pack(pady=50)

        button_style = {"font": ("Inter", 18, "bold"), "fg": "white",
                        "activeforeground": "white",
                        "relief": tk.RAISED, "bd": 3, "padx": 20, "pady": 10, "cursor": "hand2"}

        # Level 1
        play_level_one_button = tk.Button(self.background_canvas, text="Level 1", command=lambda: self.select_level("Level 1"),
                                         **button_style, bg="#28a745", activebackground="#218838")
        play_level_one_button.pack(pady=15)
        play_level_one_button.bind("<Button-1>", lambda e: (play_sound('click'), self.app._animate_button_pop(e)))
        play_level_one_button.bind("<Enter>", self.app._on_button_enter)
        play_level_one_button.bind("<Leave>", self.app._on_button_leave)

        # Level 2: Famous food in Hyderabad (India)
        play_level_two_button = tk.Button(self.background_canvas, text="Level 2: Famous food in Hyderabad", command=lambda: self.select_level("Level 2: Famous food in Hyderabad"),
                                         **button_style, bg="#17a2b8", activebackground="#138496")
        play_level_two_button.pack(pady=15)
        play_level_two_button.bind("<Button-1>", lambda e: (play_sound('click'), self.app._animate_button_pop(e)))
        play_level_two_button.bind("<Enter>", self.app._on_button_enter)
        play_level_two_button.bind("<Leave>", self.app._on_button_leave)

        # Level 3: Famous places in Hyderabad (India)
        play_level_three_button = tk.Button(self.background_canvas, text="Level 3: Famous places in Hyderabad", command=lambda: self.select_level("Level 3: Famous places in Hyderabad"),
                                           **button_style, bg="#6f42c1", activebackground="#563d7c")
        play_level_three_button.pack(pady=15)
        play_level_three_button.bind("<Button-1>", lambda e: (play_sound('click'), self.app._animate_button_pop(e)))
        play_level_three_button.bind("<Enter>", self.app._on_button_enter)
        play_level_three_button.bind("<Leave>", self.app._on_button_leave)


        back_button = tk.Button(self.background_canvas, text="Back to Main Menu", command=self.go_back_to_main_menu,
                                **button_style, bg="#6c757d", activebackground="#5a6268")
        back_button.pack(pady=15)
        back_button.bind("<Button-1>", lambda e: (play_sound('click'), self.app._animate_button_pop(e)))
        back_button.bind("<Enter>", self.app._on_button_enter)
        back_button.bind("<Leave>", self.app._on_button_leave)

    def select_level(self, level_name):
        play_sound('click')
        self.destroy()
        # Pass a default username "Player" as the username option was removed
        self.app.show_game_page(username="Player", level=level_name)

    def go_back_to_main_menu(self):
        play_sound('click')
        self.destroy()
        self.app.show_start_page()


# --- Congratulations Page (Modified to be a tk.Frame) ---
class CongratulationsPage(tk.Frame): # Changed from tk.Toplevel to tk.Frame
    def __init__(self, master, app_instance): # Now accepts master (parent frame)
        super().__init__(master, bg="#2c3e50") # Set background
        self.app = app_instance
        self.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(self, bg="#2c3e50", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        self.label = tk.Label(self.canvas, text="CONGRATULATIONS!", font=("Inter", 60, "bold"), # Increased font size to 60
                              background="#2c3e50", foreground="#f1c40f")
        
        # Ensure canvas dimensions are updated before placing the label for centering
        self.canvas.update_idletasks() 
        center_x = self.canvas.winfo_width() / 2
        center_y = self.canvas.winfo_height() / 2 # New: Get vertical center as well
        
        self.label_id = self.canvas.create_window(center_x, center_y, window=self.label) # Centered horizontally and vertically

        self.confetti_particles = []
        self.num_particles = 150 # More particles
        self.create_confetti()
        self.animate_confetti()

        # Position button at bottom right
        self.main_menu_button = tk.Button(self, text="Go to Main Menu", command=self.go_to_main_menu,
                                           font=("Inter", 12, "bold"), bg="#3498db", fg="white",
                                           activebackground="#5dade2", activeforeground="white",
                                           relief=tk.RAISED, bd=3, padx=15, pady=8, cursor="hand2")
        self.main_menu_button.place(relx=0.98, rely=0.98, anchor="se")
        self.main_menu_button.bind("<Button-1>", lambda e: play_sound('click'))

        play_sound('win') # Play win sound

    def create_confetti(self):
        colors = ["#e74c3c", "#f39c12", "#f1c40f", "#2ecc71", "#3498db", "#9b59b6", "#ecf0f1", "#1abc9c", "#FF69B4", "#ADFF2F"] # More vibrant
        
        # Ensure canvas dimensions are updated before calculating centers
        self.canvas.update_idletasks() 
        center_x = self.canvas.winfo_width() / 2 if self.canvas.winfo_width() > 1 else 300
        center_y = self.canvas.winfo_height() / 4 if self.canvas.winfo_height() > 1 else 100 # Start higher up

        for _ in range(self.num_particles):
            size = random.randint(5, 15)
            color = random.choice(colors)
            
            # Initial position near center, spread out
            x_start = center_x + random.randint(-50, 50)
            y_start = center_y + random.randint(-20, 20)

            # Random shape
            if random.random() < 0.5: # 50% chance for rectangle
                shape_id = self.canvas.create_rectangle(x_start, y_start, x_start + size, y_start + size, fill=color, outline=color)
            else: # 50% chance for oval (circle)
                shape_id = self.canvas.create_oval(x_start, y_start, x_start + size, y_start + size, fill=color, outline=color)
            
            # Initial explosion velocity (outwards)
            angle = random.uniform(0, 2 * math.pi)
            initial_speed = random.uniform(3, 8) # Initial burst speed
            
            dx = initial_speed * math.cos(angle)
            dy = initial_speed * math.sin(angle) - random.uniform(1, 3) # Make it go slightly upwards initially

            self.confetti_particles.append({
                'id': shape_id,
                'dx': dx,
                'dy': dy,
                'color': color,
                'size': size,
                'initial_y': y_start, # Keep track for reset
                'drift_factor': random.uniform(-0.1, 0.1) # New: horizontal drift
            })

    def animate_confetti(self):
        canvas_height = self.canvas.winfo_height() if self.canvas.winfo_height() > 1 else 400
        canvas_width = self.canvas.winfo_width() if self.canvas.winfo_width() > 1 else 600

        gravity = 0.5 # Simulate gravity

        for particle in self.confetti_particles:
            particle['dy'] += gravity # Apply gravity
            particle['dx'] += particle['drift_factor'] # Apply horizontal drift
            self.canvas.move(particle['id'], particle['dx'], particle['dy'])
            
            x1, y1, x2, y2 = self.canvas.coords(particle['id'])

            # Simple bounds check for horizontal movement (bounce off walls)
            if x1 <= 0 or x2 >= canvas_width:
                particle['dx'] *= -0.8 # Reverse and dampen horizontal speed
            
            # If particle goes off screen (bottom), reset it to the top with new random properties
            if y1 > canvas_height:
                size = random.randint(5, 15)
                color = random.choice(["#e74c3c", "#f39c12", "#f1c40f", "#2ecc71", "#3498db", "#9b59b6", "#ecf0f1", "#1abc9c", "#FF69B4", "#ADFF2F"])
                
                # Delete old shape and create new one
                self.canvas.delete(particle['id'])
                
                x_new = random.randint(0, canvas_width - size)
                y_new = random.randint(-50, -10) # Start above canvas
                
                if random.random() < 0.5:
                    new_shape_id = self.canvas.create_rectangle(x_new, y_new, x_new + size, y_new + size, fill=color, outline=color)
                else:
                    new_shape_id = self.canvas.create_oval(x_new, y_new, x_new + size, y_new + size, fill=color, outline=color)
                
                # Reset velocities for new particle (just falling this time, no initial burst)
                particle['id'] = new_shape_id
                particle['dx'] = random.uniform(-2, 2) + particle['drift_factor'] # Incorporate drift on reset
                particle['dy'] = random.uniform(2, 5) # Just fall
                particle['color'] = color
                particle['size'] = size
                particle['drift_factor'] = random.uniform(-0.1, 0.1) # New drift factor on reset

        self.after(20, self.animate_confetti) # Faster update for smoother animation

    def go_to_main_menu(self):
        play_sound('click') # Sound for button click
        self.destroy() # Destroy the frame
        self.app.show_start_page()


# --- Main Crossword Puzzle Game (NO BACKGROUND IMAGE CHANGES HERE) ---
class CrosswordPuzzle(tk.Frame):
    def __init__(self, master, username, level, app_instance, is_first_time_player=False): # Added app_instance and is_first_time_player
        print("CrosswordPuzzle: Initializing...") # Debug print
        super().__init__(master, bg="#f0f0f0") # Keep original background
        self.master = master
        self.username, self.current_level_name = username, level
        self.app_instance = app_instance # Store app_instance
        self.pack(fill=tk.BOTH, expand=True)

        self._init_game_vars()
        self._create_widgets()

        # Load puzzle after UI is created and visible
        self.master.after(500, lambda: self.load_puzzle(self.current_level_name))
        
        self.tutorial_active = is_first_time_player # Set tutorial flag based on input
        self.tutorial_overlay = None
        self.tutorial_message_label = None
        self.current_tutorial_step = 0
        self.tutorial_highlighted_elements = [] # To keep track of elements highlighted by tutorial
        
        # Define tutorial steps with target_widget for direct access
        self.tutorial_steps = [
            {"message": "Welcome to the puzzle! Let's learn how to play. Click on a numbered cell to select a word.", 
             "target_type": "cell", "target_pos": (0,6), "target_widget": None}, # Target cell for level 1: (0,6) (SPORTSCOMPLEX)
            {"message": "Great! Now you can type a letter. Try typing 'S'.", 
             "target_type": "type", "target_char": "S", "target_widget": None},
            {"message": "Excellent! You can type the rest of the word, or navigate using arrow keys. Let's try checking your answer. Click the 'Check Answer' button.", 
             "target_type": "button", "target_button": "Check Answer", "target_widget": None},
            {"message": "The tutorial is complete! Enjoy playing!", "target_type": "finish"}
        ]

        if self.tutorial_active:
            # Delay starting tutorial slightly to ensure all widgets are rendered
            self.master.after(1000, self._start_tutorial) 
            
        print("CrosswordPuzzle: Initialization complete.") # Debug print

    def _init_game_vars(self):
        self.WORDS, self.CLUES, self.GRID_SIZE = [], {}, 0
        self.grid_data, self.blocked, self.cell_numbers = [], [], {}
        self.entries, self.word_cells, self.word_positions = {}, {}, {}
        self.used_cells, self.space_cells, self.solved_words_keys = set(), set(), set()
        self.current_word_direction, self.current_word_number, self.selected_cell = None, None, None
        self.hints_remaining, self.hint_mode, self.hinted_cells = 3, False, set()
        self.start_time, self.timer_id, self.elapsed_time_seconds = None, None, 0
        self.puzzle_solved_flag = False # New flag to track if puzzle is solved

        # New variables for score and accuracy
        self.total_puzzle_chars = 0
        self.correctly_solved_chars = 0
        self.final_accuracy = 0.0
        self.final_score = 0

    def _setup_grid_structure(self):
        # Initialize all cells as blocked (True)
        self.grid_data = [['' for _ in range(self.GRID_SIZE)] for _ in range(self.GRID_SIZE)]
        self.blocked = [[True for _ in range(self.GRID_SIZE)] for _ in range(self.GRID_SIZE)]
        self.cell_numbers, self.word_cells, self.word_positions = {}, {}, {}
        self.used_cells.clear()
        self.space_cells.clear()
        self.total_puzzle_chars = 0 # Reset total characters

        # Populate words and mark cells
        for r, c, word, direction, num in self.WORDS:
            self._mark_word_cells(r, c, word.upper(), direction, num)
            self._build_word_positions(r, c, word.upper(), direction, num)
            self.total_puzzle_chars += len(word.replace(' ', '')) # Count only non-space characters

        # Set cell numbers for words
        for r, c, word, direction, num in self.WORDS:
            self.cell_numbers[(r, c)] = num

    def get_word_info_for_cell(self, pos, preferred_direction=None):
        if pos not in self.word_cells: return None
        word_infos = self.word_cells[pos]
        
        # Prioritize preferred direction
        if preferred_direction:
            for info in word_infos:
                if info['direction'] == preferred_direction:
                    return info
        
        # Then prioritize current word direction if set
        if self.current_word_direction:
            for info in word_infos:
                if info['direction'] == self.current_word_direction:
                    return info

        # Otherwise, return the first one found
        return word_infos[0] if word_infos else None

    def _mark_word_cells(self, r: int, c: int, word: str, direction: str, number: int):
        for i, ch in enumerate(word):
            row, col = (r + i if direction == 'down' else r), (c + i if direction == 'across' else c)
            if not (0 <= row < self.GRID_SIZE and 0 <= col < self.GRID_SIZE):
                print(f"Warning: Word '{word}' at ({r},{c}) goes out of bounds."); continue
            
            # Check for conflicts (different letter in occupied cell)
            current_char_in_grid = self.grid_data[row][col]
            if current_char_in_grid and current_char_in_grid != ' ' and current_char_in_grid != ch:
                print(f"Conflict: Cell ({row},{col}) already has '{current_char_in_grid}', trying to place '{ch}' for word '{word}' ({number} {direction}).")
                # This warning highlights if puzzle data defines conflicting overlaps.
                # The code will still place the new character, overwriting the old one.
            # Only mark actual letter cells as not blocked
            if ch != ' ':
                self.blocked[row][col] = False
                self.used_cells.add((row, col))
                self.grid_data[row][col] = ch # Store the character
            else:
                # If it's a space within a word, treat it as a special space cell
                self.space_cells.add((row, col))
                self.grid_data[row][col] = ' ' # Store space character

            if (row, col) not in self.word_cells:
                self.word_cells[(row, col)] = []
            self.word_cells[(row, col)].append({
                'char': ch,
                'word': word,
                'direction': direction,
                'number': number,
                'position_in_word': i
            })

    def _build_word_positions(self, r: int, c: int, word: str, direction: str, number: int):
        positions = []
        for i, ch in enumerate(word):
            if ch != ' ': # Only count actual letters for positions
                row, col = (r + i if direction == 'down' else r), (c + i if direction == 'across' else c)
                if 0 <= row < self.GRID_SIZE and 0 <= col < self.GRID_SIZE:
                    positions.append((row, col))
        self.word_positions[number] = {
            'positions': positions,
            'direction': direction,
            'start_pos': (r, c),
            'word_text': word
        }

    def _create_widgets(self):
        print("CrosswordPuzzle: Creating widgets...") # Debug print
        # Top bar
        top_bar_frame = tk.Frame(self, bg='#f0f0f0')
        top_bar_frame.pack(fill=tk.X, pady=(10, 5), padx=20)

        player_label = tk.Label(top_bar_frame, text=f"Player: {self.username} | Level: {self.current_level_name}", font=("Inter", 14, "bold"), fg="#2c3e50", bg="#f0f0f0")
        player_label.pack(side=tk.LEFT, padx=10)

        title_label = tk.Label(top_bar_frame, text="BVRITH Crossword Puzzle", font=("Inter", 28, "bold"), fg="#2c3e50", bg="#f0f0f0")
        title_label.pack(side=tk.TOP, expand=True)

        self.direction_label = tk.Label(top_bar_frame, text="Click on a numbered cell to start", font=('Arial', 10, 'italic'), bg='#f0f0f0', fg='#7f8c8d')
        self.direction_label.pack(side='right', padx=10)

        self.timer_label = tk.Label(top_bar_frame, text="Time: 00:00", font=("Inter", 14, "bold"), fg="#2c3e50", bg="#f0f0f0")
        self.timer_label.pack(side='right', padx=10)

        # NEW: Feedback label for check_answer results
        self.feedback_label = tk.Label(top_bar_frame, text="", font=("Inter", 12, "bold"), fg="#2c3e50", bg="#f0f0f0")
        self.feedback_label.pack(side=tk.RIGHT, padx=10) # Position it next to the timer

        # Control buttons (moved to pack at the bottom before content_frame)
        self.button_frame = tk.Frame(self, bg='#f0f0f0') # Corrected packing order: pack button_frame to the BOTTOM
        self.button_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=(5, 10), padx=20)
        self.create_control_buttons() # Populate buttons within the frame

        # Content frame (main grid and clues area)
        content_frame = tk.Frame(self, bg='#f0f0f0') # This frame now expands to fill remaining space
        content_frame.pack(fill='both', expand=True, pady=10, padx=20)

        self.grid_container = tk.Frame(content_frame, bg='#f0f0f0', bd=2, relief=tk.SUNKEN)
        self.grid_container.pack(side='left', padx=(0, 20), fill='both', expand=False)

        self.clues_section = tk.Frame(content_frame, bg='#f0f0f0', bd=2, relief=tk.SUNKEN)
        self.clues_section.pack(side='right', fill='both', expand=True)
        print("CrosswordPuzzle: Widgets created.") # Debug print

    def create_puzzle_grid(self):
        for widget in self.grid_container.winfo_children():
            widget.destroy()

        grid_frame = tk.Frame(self.grid_container, bg='#f0f0f0'); grid_frame.pack(expand=True, padx=5, pady=5)
        self.entries = {}

        for r in range(self.GRID_SIZE):
            for c in range(self.GRID_SIZE):
                pos = (r, c)
                # If a cell is blocked (not part of any word)
                if self.blocked[r][c]:
                    entry = tk.Entry(grid_frame, width=2, font=('Arial', 12), justify='center', bg='#2c3e50', fg='#2c3e50', state='disabled', relief='solid', bd=1, disabledbackground='#2c3e50', disabledforeground='#2c3e50', insertbackground='#2c3e50')
                # If it's a designated space within a word (e.g., "DOUBLE KAMEETHA")
                elif pos in self.space_cells:
                    entry = tk.Entry(grid_frame, width=2, font=('Arial', 12, 'bold'), justify='center', bg='#ff9999', state='disabled', relief='solid', bd=1)
                # Otherwise, it's an editable word cell
                else:
                    entry = tk.Entry(grid_frame, width=2, font=('Arial', 12, 'bold'), justify='center', bg='white', relief='solid', bd=1, highlightthickness=2, highlightcolor='#3498db', insertbackground='black')
                    entry.bind('<KeyPress>', self.on_key_press); entry.bind('<FocusIn>', lambda e, pos=pos: self.on_cell_focus(pos))
                    entry.bind('<FocusOut>', self.clear_highlights); entry.bind('<Button-1>', lambda e, pos=pos: self.on_cell_click(pos))
                self.entries[pos] = entry
                entry.grid(row=r, column=c, padx=0, pady=0)

                # Add cell number label if applicable
                if pos in self.cell_numbers:
                    tk.Label(grid_frame, text=str(self.cell_numbers[pos]), font=('Arial', 6, 'bold'), bg='white', fg='#e74c3c', relief='flat', bd=0).place(in_=entry, x=1, y=1, anchor='nw')

                # If this cell was hinted previously, fill it and disable
                if pos in self.hinted_cells:
                    entry.delete(0, tk.END) # Clear existing text
                    entry.insert(0, self.grid_data[r][c])
                    entry.config(state='disabled', bg='#fff3cd', fg='#34495e') # Hinted cell appearance

    def create_clues_section(self):
        for widget in self.clues_section.winfo_children():
            widget.destroy()

        tk.Label(self.clues_section, text="CLUES", font=('Arial', 16, 'bold'), bg='#f0f0f0', fg='#2c3e50').pack(pady=(10, 5))

        # --- MODIFIED: Removed scrollbar ---
        # The clues will now simply fill the available space.
        # If there are too many clues for the height, they will be cut off.
        # If you need scrolling without a visible scrollbar, a different approach (e.g.,
        # a custom scrollable frame or text widget) would be required, but for simple
        # removal of the scrollbar, just remove the scrollbar creation and canvas binding.
        self.clues_inner_frame = tk.Frame(self.clues_section, bg='#f0f0f0')
        self.clues_inner_frame.pack(fill='both', expand=True, padx=10, pady=5)
        # --- END MODIFIED SECTION ---

        # Display clues
        for num in sorted(self.CLUES.keys()):
            clue_text = self.CLUES[num]
            clue_label = tk.Label(self.clues_inner_frame, text=f"{num}. {clue_text}", font=('Arial', 10), bg='#f0f0f0', fg='#2c3e50', wraplength=350, justify=tk.LEFT, anchor='w')
            clue_label.pack(fill=tk.X, pady=2, padx=5)

    def create_control_buttons(self):
        button_font = ("Inter", 10, "bold")
        common_button_style = {"fg": "white", "activeforeground": "white",
                               "relief": tk.RAISED, "bd": 3, "padx": 15, "pady": 8, "cursor": "hand2"}
        
        # Check Answer Button
        self.check_button = tk.Button(self.button_frame, text="Check Answer ✔️", command=self.check_answer, font=button_font, **common_button_style,
                                 bg="#3498db", activebackground="#5dade2")
        self.check_button.pack(side=tk.LEFT, padx=5, pady=5)
        self.check_button.bind("<Button-1>", lambda e: (play_sound('click'), self.app_instance._animate_button_pop(e)))
        self.check_button.bind("<Enter>", self.app_instance._on_button_enter)
        self.check_button.bind("<Leave>", self.app_instance._on_button_leave)

        # Hint Button
        self.hint_button = tk.Button(self.button_frame, text=f"Hint ({self.hints_remaining}) 💡", command=self.give_hint, font=button_font, **common_button_style,
                                bg="#e67e22", activebackground="#f39c12")
        self.hint_button.pack(side=tk.LEFT, padx=5, pady=5)
        self.hint_button.bind("<Button-1>", lambda e: (play_sound('click'), self.app_instance._animate_button_pop(e)))
        self.hint_button.bind("<Enter>", self.app_instance._on_button_enter)
        self.hint_button.bind("<Leave>", self.app_instance._on_button_leave)
        # self.hint_button = hint_button # Store reference to update text

        # Clear Grid Button
        self.clear_button = tk.Button(self.button_frame, text="Clear Grid 🗑️", command=self.clear_grid, font=button_font, **common_button_style,
                                 bg="#9b59b6", activebackground="#af7ac5")
        self.clear_button.pack(side=tk.LEFT, padx=5, pady=5)
        self.clear_button.bind("<Button-1>", lambda e: (play_sound('click'), self.app_instance._animate_button_pop(e)))
        self.clear_button.bind("<Enter>", self.app_instance._on_button_enter)
        self.clear_button.bind("<Leave>", self.app_instance._on_button_leave)

        # Reset Puzzle Button
        self.reset_button = tk.Button(self.button_frame, text="Reset Puzzle 🔄", command=self.reset_puzzle, font=button_font, **common_button_style,
                                 bg="#e74c3c", activebackground="#ec7063")
        self.reset_button.pack(side=tk.LEFT, padx=5, pady=5)
        self.reset_button.bind("<Button-1>", lambda e: (play_sound('click'), self.app_instance._animate_button_pop(e)))
        self.reset_button.bind("<Enter>", self.app_instance._on_button_enter)
        self.reset_button.bind("<Leave>", self.app_instance._on_button_leave)

        # New Game Button
        self.new_game_button = tk.Button(self.button_frame, text="New Game 🏠", command=self.go_to_new_game, font=button_font, **common_button_style,
                                     bg="#6c757d", activebackground="#5a6268")
        self.new_game_button.pack(side=tk.LEFT, padx=5, pady=5)
        self.new_game_button.bind("<Button-1>", lambda e: (play_sound('click'), self.app_instance._animate_button_pop(e)))
        self.new_game_button.bind("<Enter>", self.app_instance._on_button_enter)
        self.new_game_button.bind("<Leave>", self.app_instance._on_button_leave)

    def go_to_new_game(self):
        play_sound('click')
        if CustomConfirmDialog(self.master, "Confirm", "Are you sure you want to start a new game?\nYour current progress will be lost.", width=450, height=180).result:
            self.stop_timer()
            self.destroy()
            self.app_instance.show_start_page() # Use app_instance to navigate

    def load_puzzle(self, level_name):
        print(f"CrosswordPuzzle: Loading puzzle for level '{level_name}'...") # Debug print
        puzzle_data = PUZZLES_BY_LEVEL.get(level_name)
        if puzzle_data:
            self.WORDS = puzzle_data["words"]
            self.CLUES = puzzle_data["clues"]
            self.GRID_SIZE = puzzle_data["grid_size"]
            self._setup_grid_structure()
            self.create_puzzle_grid()
            self.create_clues_section()
            self.start_timer()
            self.update_feedback_label() # Initialize feedback label
            print("CrosswordPuzzle: Puzzle loaded successfully.") # Debug print
        else:
            CustomMessageDialog(self.master, "Error", f"Puzzle data for level '{level_name}' not found.", width=350, height=150)
            print(f"CrosswordPuzzle: Error - Puzzle data for level '{level_name}' not found.") # Debug print

    def start_timer(self):
        if self.timer_id: self.master.after_cancel(self.timer_id) # Cancel any existing timer
        self.start_time = time.time()
        self.update_timer()

    def update_timer(self):
        if self.start_time is not None:
            self.elapsed_time_seconds = int(time.time() - self.start_time)
            minutes, seconds = divmod(self.elapsed_time_seconds, 60)
            self.timer_label.config(text=f"Time: {minutes:02d}:{seconds:02d}")
        self.timer_id = self.master.after(1000, self.update_timer)

    def stop_timer(self):
        if self.timer_id:
            self.master.after_cancel(self.timer_id)
            self.timer_id = None

    def on_cell_click(self, pos):
        r, c = pos
        # If tutorial is active, only allow clicking the target cell
        if self.tutorial_active:
            current_step_info = self.tutorial_steps[self.current_tutorial_step]
            if current_step_info.get("target_type") == "cell" and current_step_info.get("target_pos") == pos:
                self._show_tutorial_step(self.current_tutorial_step + 1)
            else:
                self._display_tutorial_message(f"Please click on the highlighted cell at {current_step_info.get('target_pos')}.")
            return # Prevent normal cell click logic during tutorial until allowed

        # Only allow clicking on non-blocked, non-hinted cells
        if self.blocked[r][c] or pos in self.hinted_cells:
            return

        play_sound('click')

        # Clear highlights from previously selected word
        self.clear_highlights()
        
        self.selected_cell = pos
        self.direction_label.config(text="Select direction or type") # Reset direction label

        word_infos_at_pos = self.word_cells.get(pos, [])
        if not word_infos_at_pos:
            self.direction_label.config(text="No word starts or crosses here.")
            self.current_word_direction = None
            self.current_word_number = None
            return

        # If multiple words cross at this cell, allow user to choose direction
        if len(word_infos_at_pos) > 1:
            self.show_direction_choice(pos, word_infos_at_pos)
        else:
            # Only one word, auto-select it
            chosen_info = word_infos_at_pos[0]
            self.current_word_direction = chosen_info['direction']
            self.current_word_number = chosen_info['number']
            self.highlight_word(self.current_word_number, self.current_word_direction)
            self.direction_label.config(text=f"Clue {self.current_word_number} ({self.current_word_direction.capitalize()}): {self.CLUES.get(self.current_word_number)}")
            self.entries[pos].focus_set() # Set focus to the clicked cell

    def show_direction_choice(self, pos, word_infos):
        # Create a mini pop-up menu or labels for direction choice
        popup = tk.Menu(self.master, tearoff=0)
        
        for info in word_infos:
            direction = info['direction']
            number = info['number']
            word_text = info['word'] # The full word string
            clue = self.CLUES.get(number, "No clue available")
            
            # Use a lambda to pass the selected direction and word number
            popup.add_command(label=f"{direction.capitalize()} (Clue {number})",
                              command=lambda d=direction, n=number: self.set_word_and_highlight(pos, d, n))
        
        try:
            # Display the popup at the mouse click position
            self.master.tk_popup(self.master.winfo_pointerx(), self.master.winfo_pointery())
        finally:
            # Make sure to grab and ungrab correctly
            popup.grab_release()

    def set_word_and_highlight(self, pos, direction, number):
        self.current_word_direction = direction
        self.current_word_number = number
        self.highlight_word(number, direction)
        self.direction_label.config(text=f"Clue {number} ({direction.capitalize()}): {self.CLUES.get(number)}")
        self.entries[pos].focus_set()

    def highlight_word(self, word_number, direction):
        if word_number not in self.word_positions: return
        
        word_info = self.word_positions[word_number]
        
        # Ensure the stored direction matches the one we're highlighting for
        if word_info['direction'] != direction:
            # Find the correct word info if multiple directions are present for this number
            for r_start, c_start, word_txt, d, num in self.WORDS:
                if num == word_number and d == direction:
                    # Reconstruct positions for this specific word/direction
                    current_positions = []
                    for i, char_in_word in enumerate(word_txt):
                        if char_in_word != ' ':
                            row, col = (r_start + i if d == 'down' else r_start), (c_start + i if d == 'across' else c_start)
                            current_positions.append((row, col))
                    actual_positions = current_positions
                    break
            else: # If loop completes without finding, something is wrong
                print(f"Error: Could not find word positions for number {word_number} with direction {direction}.")
                return
        else:
            actual_positions = word_info['positions']

        for r, c in actual_positions:
            entry = self.entries.get((r, c))
            if entry and entry['state'] == 'normal': # Only highlight editable cells
                entry.config(highlightbackground='blue', highlightcolor='blue')
                entry.tk_focusFollowsMouse() # Keep focus on the selected word
            elif entry and entry['state'] == 'disabled' and (r,c) in self.hinted_cells:
                entry.config(highlightbackground='orange', highlightcolor='orange')


    def clear_highlights(self, event=None):
        # Clear highlights only if the focus is moving away from any entry
        if event and self.master.focus_get() and isinstance(self.master.focus_get(), tk.Entry):
            # If the new focus is still an Entry widget, don't clear all highlights
            # This allows smooth navigation between cells without clearing highlight
            return
            
        for pos in self.entries:
            entry = self.entries[pos]
            if entry['state'] == 'normal':
                entry.config(highlightbackground='#3498db', highlightcolor='#3498db') # Reset to default highlight
            elif entry['state'] == 'disabled' and pos in self.hinted_cells:
                entry.config(highlightbackground='orange', highlightcolor='orange') # Maintain orange for hinted cells

        # Also clear current word selection
        self.current_word_direction = None
        self.current_word_number = None
        if self.selected_cell and not self.entries[self.selected_cell]['state'] == 'disabled':
            self.entries[self.selected_cell].config(highlightbackground='#3498db', highlightcolor='#3498db')
        self.selected_cell = None
        self.direction_label.config(text="Click on a numbered cell to start")

    def on_key_press(self, event):
        # If tutorial is active, only allow typing the target character in the target cell
        if self.tutorial_active:
            current_step_info = self.tutorial_steps[self.current_tutorial_step]
            if current_step_info.get("target_type") == "type" and self.selected_cell == self.tutorial_steps[self.current_tutorial_step-1].get("target_pos"):
                if event.char.upper() == current_step_info.get("target_char"):
                    entry = self.entries[self.selected_cell]
                    entry.delete(0, tk.END)
                    entry.insert(0, event.char.upper())
                    self._show_tutorial_step(self.current_tutorial_step + 1)
                    self.update_feedback_label() # Update feedback after typing in tutorial
                    return "break"
                else:
                    self._display_tutorial_message(f"Please type '{current_step_info.get('target_char')}'.")
                    return "break" # Prevent other keys during tutorial typing step
            else:
                return "break" # Prevent any key presses if not in typing step of tutorial

        # Only process if a cell is selected and it's a letter/backspace/delete
        if not self.selected_cell or self.entries[self.selected_cell]['state'] == 'disabled':
            return "break" # Prevent typing if no cell selected or cell is disabled

        key = event.char.upper()
        entry = self.entries[self.selected_cell]

        # Allow Backspace and Delete keys
        if event.keysym == 'BackSpace':
            entry.delete(0, tk.END)
            self.update_feedback_label() # Update feedback after deleting
            # Move to previous cell in current word if available
            self.move_focus_in_word(-1)
            return "break" # Prevent default backspace behavior (which deletes from Entry first)
        elif event.keysym == 'Delete':
            entry.delete(0, tk.END)
            self.update_feedback_label() # Update feedback after deleting
            return "break" # Prevent default delete behavior
        elif 'A' <= key <= 'Z':
            entry.delete(0, tk.END) # Clear current content
            entry.insert(0, key) # Insert new character
            self.update_feedback_label() # Update feedback after inserting
            # Move focus to the next cell in the current word
            self.move_focus_in_word(1)
            return "break" # Prevent default Tkinter key handling
        
        return "break" # Prevent typing any other characters

    def move_focus_in_word(self, step):
        if not self.current_word_number or not self.current_word_direction:
            return

        word_info = None
        # Find the correct word_info from self.WORDS based on current_word_number and current_word_direction
        for r_start, c_start, word_text, direction, num in self.WORDS:
            if num == self.current_word_number and direction == self.current_word_direction:
                word_info = {'start_pos': (r_start, c_start), 'word_text': word_text, 'direction': direction}
                break
        
        if not word_info: return

        current_r, current_c = self.selected_cell
        word_len = len(word_info['word_text'])
        start_r, start_c = word_info['start_pos']

        current_index_in_word = -1
        if word_info['direction'] == 'across':
            current_index_in_word = current_c - start_c
        elif word_info['direction'] == 'down':
            current_index_in_word = current_r - start_r

        if current_index_in_word == -1: return

        next_index_in_word = current_index_in_word + step
        
        while 0 <= next_index_in_word < word_len:
            if word_info['direction'] == 'across':
                next_r, next_c = start_r, start_c + next_index_in_word
            else: # 'down'
                next_r, next_c = start_r + next_index_in_word, start_c

            next_pos = (next_r, next_c)

            # Check if the next cell is part of the current word and is an editable cell (not blocked or hinted)
            if next_pos in self.entries and not self.blocked[next_r][next_c] and next_pos not in self.hinted_cells and next_pos in self.word_cells and any(info['number'] == self.current_word_number for info in self.word_cells[next_pos]):
                self.selected_cell = next_pos
                self.entries[next_pos].focus_set()
                # Ensure the highlight remains on the current word
                self.highlight_word(self.current_word_number, self.current_word_direction)
                return
            
            next_index_in_word += step # Try the next cell in the same direction

    def on_cell_focus(self, pos):
        # This function is used to handle manual focus changes, e.g., by clicking directly
        # Ensure that when a cell gains focus, its word is highlighted
        if self.selected_cell and self.selected_cell != pos:
            self.clear_highlights() # Clear old highlights if changing selected cell
        self.selected_cell = pos
        
        # Determine the word to highlight
        # If a word is already active, try to stick to that direction if the new cell is part of it
        word_info = self.get_word_info_for_cell(pos, preferred_direction=self.current_word_direction)
        
        if word_info:
            self.current_word_direction = word_info['direction']
            self.current_word_number = word_info['number']
            self.highlight_word(self.current_word_number, self.current_word_direction)
            self.direction_label.config(text=f"Clue {self.current_word_number} ({self.current_word_direction.capitalize()}): {self.CLUES.get(self.current_word_number)}")
        else:
            self.direction_label.config(text="No word starts or crosses here.")
            self.current_word_direction = None
            self.current_word_number = None

    def update_feedback_label(self):
        # Calculate correct, filled, and total fillable characters
        current_correct_chars = 0
        current_filled_chars = 0
        total_fillable_chars = 0

        for r in range(self.GRID_SIZE):
            for c in range(self.GRID_SIZE):
                pos = (r, c)
                if not self.blocked[r][c] and pos not in self.space_cells:
                    total_fillable_chars += 1
                    entry = self.entries[pos]
                    user_char = entry.get().upper()
                    correct_char = self.grid_data[r][c].upper()
                    
                    if user_char:
                        current_filled_chars += 1
                        if user_char == correct_char:
                            current_correct_chars += 1
        
        if self.puzzle_solved_flag:
            self.feedback_label.config(text="Puzzle Solved!")
        elif total_fillable_chars > 0:
            current_accuracy = (current_correct_chars / total_fillable_chars) * 100
            self.feedback_label.config(text=f"Correct: {current_correct_chars}/{total_fillable_chars} ({current_accuracy:.0f}%)")
        else:
            self.feedback_label.config(text="Enter letters to check progress")


    def check_answer(self):
        # If tutorial is active, only allow clicking the target button
        if self.tutorial_active:
            current_step_info = self.tutorial_steps[self.current_tutorial_step]
            if current_step_info.get("target_type") == "button" and current_step_info.get("target_button") == "Check Answer":
                self._show_tutorial_step(self.current_tutorial_step + 1)
            else:
                self._display_tutorial_message("Please click on the highlighted 'Check Answer' button.")
            return # Prevent normal check answer logic during tutorial until allowed

        play_sound('click')
        
        if self.puzzle_solved_flag: # If puzzle already solved, no need to check again
            CustomMessageDialog(self.master, "Puzzle Solved", "This puzzle has already been solved!", width=300, height=120)
            return

        correct_count = 0
        # total_fillable_chars_entered = 0 # This variable is no longer used to trigger the "No Input" message.

        for r in range(self.GRID_SIZE):
            for c in range(self.GRID_SIZE):
                pos = (r, c)
                if not self.blocked[r][c] and pos not in self.space_cells and pos not in self.hinted_cells:
                    entry = self.entries[pos]
                    user_char = entry.get().upper()
                    correct_char = self.grid_data[r][c].upper()
                    
                    if user_char: # Only apply colors if user has entered a character
                        # total_fillable_chars_entered += 1 # No longer needed
                        if user_char == correct_char:
                            entry.config(fg='green')
                            correct_count += 1
                        else:
                            entry.config(fg='red')
                    else:
                        entry.config(fg='black') # Reset color if cell is empty and not part of a hint

        self.correctly_solved_chars = correct_count
        
        # Calculate overall puzzle completion and accuracy
        total_actual_puzzle_chars = 0
        for r_grid in range(self.GRID_SIZE):
            for c_grid in range(self.GRID_SIZE):
                pos_grid = (r_grid, c_grid)
                if not self.blocked[r_grid][c_grid] and pos_grid not in self.space_cells:
                    total_actual_puzzle_chars += 1
        
        # Calculate accuracy based on all fillable cells
        if total_actual_puzzle_chars > 0:
            self.final_accuracy = (self.correctly_solved_chars / total_actual_puzzle_chars) * 100
        else:
            self.final_accuracy = 0.0

        # Update the feedback label immediately after checking colors
        self.update_feedback_label() 

        # Check if the entire puzzle is solved (all non-blocked cells match solution)
        is_puzzle_completely_solved = True
        for r in range(self.GRID_SIZE):
            for c in range(self.GRID_SIZE):
                pos = (r, c)
                if not self.blocked[r][c] and pos not in self.space_cells:
                    entry = self.entries[pos]
                    user_char = entry.get().upper()
                    correct_char = self.grid_data[r][c].upper()
                    if user_char != correct_char:
                        is_puzzle_completely_solved = False
                        break
            if not is_puzzle_completely_solved:
                break

        if is_puzzle_completely_solved:
            self.puzzle_solved_flag = True
            self.stop_timer()
            # Calculate score: Time-based + Accuracy bonus
            time_penalty = self.elapsed_time_seconds // 60 # 1 point penalty per minute
            self.final_score = max(0, 1000 - time_penalty * 10) # Base score 1000, max 10 points per min
            
            CustomMessageDialog(self.master, "Puzzle Solved!",
                                f"Congratulations! You solved the puzzle!\n"
                                f"Time Taken: {self.elapsed_time_seconds // 60:02d}:{self.elapsed_time_seconds % 60:02d}\n"
                                f"Accuracy: {self.final_accuracy:.2f}%\n"
                                f"Score: {self.final_score}",
                                width=400, height=250)
            
            # Disable all entry fields after puzzle is solved
            for r in range(self.GRID_SIZE):
                for c in range(self.GRID_SIZE):
                    entry = self.entries[(r,c)]
                    if entry['state'] == 'normal':
                        entry.config(state='disabled', fg='green') # Lock solved cells in green
            
            self.app_instance.show_congratulations_page() # Go to congratulations page
        # --- MODIFIED: Removed the 'else' block that contained the "No Input" message.


    def give_hint(self):
        play_sound('hint')
        if self.hints_remaining > 0:
            unsolved_cells = []
            for r in range(self.GRID_SIZE):
                for c in range(self.GRID_SIZE):
                    pos = (r, c)
                    if not self.blocked[r][c] and pos not in self.space_cells and pos not in self.hinted_cells:
                        entry = self.entries[pos]
                        user_char = entry.get().upper()
                        correct_char = self.grid_data[r][c].upper()
                        if user_char != correct_char: # Find an unsolved cell
                            unsolved_cells.append(pos)
            
            if unsolved_cells:
                hint_pos = random.choice(unsolved_cells)
                r, c = hint_pos
                self.entries[hint_pos].delete(0, tk.END)
                self.entries[hint_pos].insert(0, self.grid_data[r][c])
                self.entries[hint_pos].config(state='disabled', bg='#fff3cd', fg='#34495e') # Change color for hinted cell
                self.hinted_cells.add(hint_pos)
                self.hints_remaining -= 1
                self.hint_button.config(text=f"Hint ({self.hints_remaining}) 💡")
                self.update_feedback_label() # Update feedback after hint
            else:
                CustomMessageDialog(self.master, "No Hints Needed", "All cells are either correct or hinted already!", width=350, height=150)
        else:
            CustomMessageDialog(self.master, "No Hints Left", "You have no hints remaining!", width=300, height=120)

    def clear_grid(self):
        play_sound('click')
        if CustomConfirmDialog(self.master, "Confirm Clear", "Are you sure you want to clear the entire grid?\n(Hinted letters will remain)", width=450, height=180).result:
            for r in range(self.GRID_SIZE):
                for c in range(self.GRID_SIZE):
                    pos = (r, c)
                    entry = self.entries[pos]
                    if entry['state'] == 'normal': # Only clear editable cells
                        entry.delete(0, tk.END)
                        entry.config(fg='black') # Reset text color
            self.clear_highlights()
            self.update_feedback_label() # Update feedback after clearing grid
            CustomMessageDialog(self.master, "Grid Cleared", "The grid has been cleared.", width=300, height=120)

    def reset_puzzle(self):
        play_sound('click')
        if CustomConfirmDialog(self.master, "Confirm Reset", "Are you sure you want to reset the puzzle?\nAll progress and hints will be lost.", width=450, height=180).result:
            self.stop_timer()
            self._init_game_vars() # Re-initialize all game variables
            self.hints_remaining = 3 # Reset hints
            self.hint_button.config(text=f"Hint ({self.hints_remaining}) 💡")
            self.puzzle_solved_flag = False # Reset solved flag
            self.load_puzzle(self.current_level_name) # Reload the current puzzle
            CustomMessageDialog(self.master, "Puzzle Reset", "The puzzle has been reset.", width=300, height=120)

    # --- Tutorial System Methods ---
    def _create_tutorial_overlay(self):
        # Create a semi-transparent overlay to block interaction
        self.tutorial_overlay = tk.Canvas(self, bg='black', alpha=0.7, highlightthickness=0)
        self.tutorial_overlay.place(x=0, y=0, relwidth=1, relheight=1)
        self.tutorial_overlay.create_rectangle(0, 0, self.winfo_width(), self.winfo_height(), fill='black', stipple="gray50")

        # Message label
        self.tutorial_message_label = tk.Label(self.tutorial_overlay, text="", font=("Inter", 16, "bold"), 
                                               bg="#34495e", fg="white", wraplength=400, justify=tk.CENTER,
                                               relief=tk.RAISED, bd=5)
        self.tutorial_overlay.create_window(self.winfo_width()/2, self.winfo_height()/2 - 50, window=self.tutorial_message_label, anchor="center")

        # Skip Tutorial Button
        self.skip_tutorial_button = tk.Button(self.tutorial_overlay, text="Skip Tutorial", command=self._skip_tutorial,
                                              font=("Inter", 12, "bold"), bg="#e74c3c", fg="white",
                                              activebackground="#ec7063", relief=tk.RAISED, bd=3, padx=10, pady=5)
        self.tutorial_overlay.create_window(self.winfo_width()/2, self.winfo_height()/2 + 100, window=self.skip_tutorial_button, anchor="center")
        
        # Ensure the overlay is on top
        self.tutorial_overlay.lift()

        # Bind clicks on the overlay to prevent interaction with underlying widgets
        self.tutorial_overlay.bind("<Button-1>", lambda e: "break")
        self.tutorial_overlay.bind("<Key>", lambda e: "break")

    def _start_tutorial(self):
        if not self.tutorial_active: return

        # Ensure puzzle grid is ready before starting tutorial
        if not self.entries:
            self.master.after(500, self._start_tutorial) # Retry after 500ms if not ready
            return

        self._create_tutorial_overlay()
        self._show_tutorial_step(0)

    def _display_tutorial_message(self, message):
        if self.tutorial_message_label:
            self.tutorial_message_label.config(text=message)
            play_sound('click') # Play sound for new message

    def _highlight_tutorial_element(self, target_type, target):
        self._clear_tutorial_highlights() # Clear previous highlights

        if target_type == "cell":
            r, c = target
            if (r, c) in self.entries:
                entry = self.entries[(r, c)]
                self.tutorial_highlighted_elements.append((entry, entry.cget('highlightbackground'), entry.cget('highlightcolor')))
                entry.config(highlightbackground='yellow', highlightcolor='yellow')
                entry.focus_set() # Set focus to the target cell
        elif target_type == "button":
            if target == "Check Answer":
                button = self.check_button
            elif target == "Hint":
                button = self.hint_button
            elif target == "Clear Grid":
                button = self.clear_button
            elif target == "Reset Puzzle":
                button = self.reset_button
            elif target == "New Game":
                button = self.new_game_button
            else:
                button = None
            
            if button:
                # Store original state (e.g., relief, border) if needed
                self.tutorial_highlighted_elements.append((button, button.cget('bg'), button.cget('relief')))
                button.config(bg='yellow', relief=tk.RIDGE) # Make it visually prominent
                # Temporarily disable other buttons to enforce interaction
                for btn in [self.check_button, self.hint_button, self.clear_button, self.reset_button, self.new_game_button]:
                    if btn != button:
                        btn.config(state='disabled')
                button.config(state='normal') # Ensure the target button is enabled

    def _clear_tutorial_highlights(self):
        for element, original_bg, original_relief_or_highlight in self.tutorial_highlighted_elements:
            if isinstance(element, tk.Entry):
                element.config(highlightbackground=original_bg, highlightcolor=original_relief_or_highlight)
            elif isinstance(element, tk.Button):
                element.config(bg=original_bg, relief=original_relief_or_highlight)
                # Re-enable all control buttons
                for btn in [self.check_button, self.hint_button, self.clear_button, self.reset_button, self.new_game_button]:
                    btn.config(state='normal')
        self.tutorial_highlighted_elements.clear()


    def _show_tutorial_step(self, step_index):
        if not self.tutorial_active: return

        if step_index >= len(self.tutorial_steps):
            self._end_tutorial()
            return

        self.current_tutorial_step = step_index
        step_info = self.tutorial_steps[step_index]
        
        self._display_tutorial_message(step_info["message"])
        self._clear_tutorial_highlights() # Clear highlights from previous step

        if step_info["target_type"] == "cell":
            self._highlight_tutorial_element("cell", step_info["target_pos"])
        elif step_info["target_type"] == "button":
            self._highlight_tutorial_element("button", step_info["target_button"])
        elif step_info["target_type"] == "finish":
            self._end_tutorial()


    def _end_tutorial(self):
        self.tutorial_active = False
        self._clear_tutorial_highlights()
        if self.tutorial_overlay:
            self.tutorial_overlay.destroy()
            self.tutorial_overlay = None
        self._display_tutorial_message("Tutorial complete! Enjoy the game!")
        # Set the flag so tutorial doesn't run again
        self.app_instance._set_first_time_played()


    def _skip_tutorial(self):
        play_sound('click')
        if CustomConfirmDialog(self.master, "Skip Tutorial", "Are you sure you want to skip the tutorial? It will not be shown again.", width=450, height=180).result:
            self._end_tutorial() # This will also set the first_time_played flag
            CustomMessageDialog(self.master, "Tutorial Skipped", "Tutorial skipped. You can now play freely!", width=300, height=120)
        

# --- Main Application Class ---
class CrosswordApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("BVRITH Crossword Puzzle Game")
        self.geometry("1000x700") # Set initial window size
        self.configure(bg="#2c3e50") # Set a default background color for the root window

        self.style = ttk.Style(self)
        self.style.theme_use('clam') # Use a modern theme

        # Initialize Pygame mixer for sounds
        try:
            pygame.mixer.init()
            print("Pygame mixer initialized.")
            # Load background music
            if os.path.exists(BACKGROUND_MUSIC_FILE):
                pygame.mixer.music.load(BACKGROUND_MUSIC_FILE)
                pygame.mixer.music.set_volume(0.3)
                pygame.mixer.music.play(-1) # Loop indefinitely
            else:
                print(f"Warning: Background music file '{BACKGROUND_MUSIC_FILE}' not found.")
        except Exception as e:
            print(f"Error initializing Pygame mixer: {e}")

        self.current_page = None
        self.is_first_time_player = self._check_first_time_player() # Check persistence

        self.show_start_page()

    # Persistence mechanism for first-time player
    FIRST_PLAY_FLAG_FILE = "first_play.flag"

    def _check_first_time_player(self):
        """Checks if the user is a first-time player based on a flag file."""
        if not os.path.exists(self.FIRST_PLAY_FLAG_FILE):
            # If file doesn't exist, it's the first time
            return True
        return False

    def _set_first_time_played(self):
        """Creates the flag file to mark that the tutorial has been shown."""
        try:
            with open(self.FIRST_PLAY_FLAG_FILE, 'w') as f:
                f.write("played")
            self.is_first_time_player = False
            print(f"Created {self.FIRST_PLAY_FLAG_FILE} to mark tutorial as shown.")
        except IOError as e:
            print(f"Error writing first play flag file: {e}")


    # Universal button animation for a better UX
    def _animate_button_pop(self, event):
        button = event.widget
        original_font_size = button.cget("font").actual('size')
        new_font_size = int(original_font_size * 1.1)
        original_padx = button.cget("padx")
        original_pady = button.cget("pady")
        new_padx = int(original_padx * 1.2)
        new_pady = int(original_pady * 1.2)

        button.config(font=("Inter", new_font_size, "bold"), padx=new_padx, pady=new_pady)
        self.after(100, lambda: button.config(font=("Inter", original_font_size, "bold"), padx=original_padx, pady=original_pady))

    def _on_button_enter(self, event):
        event.widget.config(relief=tk.GROOVE) # Sunken effect on hover
    
    def _on_button_leave(self, event):
        event.widget.config(relief=tk.RAISED) # Raised effect when not hovered

    def show_start_page(self):
        print("CrosswordApp: Showing start page...")
        if self.current_page:
            self.current_page.destroy()
            print("CrosswordApp: Destroyed previous page.")
        self.current_page = StartPage(self, self)
        print("CrosswordApp: Start page created and packed.")

    def show_level_selection_page(self):
        print("CrosswordApp: Showing level selection page...")
        if self.current_page:
            self.current_page.destroy()
            print("CrosswordApp: Destroyed previous page.")
        self.current_page = LevelSelectionPage(self, self)
        print("CrosswordApp: Level selection page created and packed.")

    def show_game_page(self, username, level):
        print(f"CrosswordApp: Showing game page for user '{username}' level '{level}'...")
        if self.current_page:
            self.current_page.destroy()
        # Pass the is_first_time_player status to the CrosswordPuzzle
        self.current_page = CrosswordPuzzle(self, username, level, self, is_first_time_player=self.is_first_time_player)
        print("CrosswordApp: Game page created and packed.")

    def show_congratulations_page(self):
        print("CrosswordApp: Showing congratulations page (as a Frame)....\")")
        if self.current_page:
            self.current_page.destroy() # Destroy the current game page
            print("CrosswordApp: Destroyed previous page.")
        # Create and pack CongratulationsPage as a Frame, setting it as current_page
        self.current_page = CongratulationsPage(self, self)
        print("CrosswordApp: Congratulations page (Frame) created and packed.")


# --- Entry Point ---
if __name__ == "__main__":
    app = CrosswordApp()
    try:
        app.mainloop()
    except KeyboardInterrupt:
        print("\nApplication interrupted by user")
    finally:
        # Clean up pygame mixer
        if pygame.mixer.get_init():
            pygame.mixer.quit()
        print("Pygame mixer quit.")