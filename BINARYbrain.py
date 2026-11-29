import pygame as pi
import random
import math
import os
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
player1=""
player2=""



pi.init()
try:
    click_sound = pi.mixer.Sound(os.path.join(BASE_DIR, "click1.wav"))
    win_sound = pi.mixer.Sound(os.path.join(BASE_DIR, "win_sound1.wav"))
    HAS_SOUND = True
except pi.error:
    HAS_SOUND = False
    print("Audio files not found — running without sound")

HEADER_HEIGHT = 60      # space at the top for the status text
FOOTER_HEIGHT = 80       # space at the bottom for the end-of-game buttons
width, height = 600, HEADER_HEIGHT + 600 + FOOTER_HEIGHT
GRID_TOP = HEADER_HEIGHT
GRID_BOTTOM = HEADER_HEIGHT + 600   # anything below this is the footer, not the board

screen = pi.display.set_mode((width, height))

# load the background image once — loading every frame would be very slow
bg_image = pi.image.load(os.path.join(BASE_DIR, "BG1.jpg")).convert()#load form device then convert to pygame format
bg_image = pi.transform.scale(bg_image, (width, height)) # stretch to fit the window exactly
pi.display.set_caption("Tic Tac Toe")
clock = pi.time.Clock()
running = True
# fonts for text on screen
big_font = pi.font.SysFont(None, 80)
small_font = pi.font.SysFont(None, 45)
tiny_font = pi.font.SysFont(None, 28)
SIGN_SIZE = 14

# ---------------- color theme ----------------
IG_COLOUR=(70, 115, 138)#colour for ingame bg
TIC_COLOUR=	(255,255,255) #colour for tic tac toc name 
LINE_COLOR = (255, 255, 255)     # crisp white grid lines
X_COLOR = (222, 93, 131)         # pischatio
O_COLOR = (255,255,0)         # blash clr
TEXT_COLOR = (255, 255, 255)
WIN_LINE_COLOR = (0,51,102)   # vivid gold, used to mark the winning row/col/diagonal
BUTTON_COLOR = (0,51,102)    #colour for buttons 
BUTTON_HOVER_COLOR = (0,0,0)
DIVIDER_COLOR = (255, 255, 255) #separates header/board/footer
RS_COLOUR= (0,51,102)#RESULT COLOUR
# the board is a 3x3 list. "" means the cell is empty.
board = [["", "", ""],
         ["", "", ""],
         ["", "", ""]]

current_player = "X"      # X always goes first
game_over = False
winner = None
winning_cells = []        # the 3 (row, col) cells that made the winning line
game_mode = None          # will become "PVP" or "PVC" after the menu

#menu buttons (left, top, width, height)
pvp_button = pi.Rect(150, 350, 300, 60)
pvc_button = pi.Rect(150, 440, 300, 60)

# ---- end-of-game bar buttons (shown only when game_over is True) ----
button_y = GRID_BOTTOM + 15
play_again_button = pi.Rect(20, button_y, 270, 50)
main_menu_button = pi.Rect(310, button_y, 270, 50)

def draw_lines():
    # horizontal lines
    pi.draw.line(screen, DIVIDER_COLOR, (0, HEADER_HEIGHT + 200), (600, HEADER_HEIGHT + 200), 4)
    pi.draw.line(screen, DIVIDER_COLOR, (0, HEADER_HEIGHT + 400), (600, HEADER_HEIGHT + 400), 4)
    # vertical lines
    pi.draw.line(screen, DIVIDER_COLOR, (200, HEADER_HEIGHT), (200, GRID_BOTTOM), 4)
    pi.draw.line(screen, DIVIDER_COLOR, (400, HEADER_HEIGHT), (400, GRID_BOTTOM), 4)

def draw_dividers():
    # separates the status text (top) from the board, and the board from the button bar (bottom)
    pi.draw.line(screen, DIVIDER_COLOR, (0, HEADER_HEIGHT), (width, HEADER_HEIGHT), 4)
    pi.draw.line(screen, DIVIDER_COLOR, (0, GRID_BOTTOM), (width, GRID_BOTTOM), 4)

def draw_marks():
    # each cell is 200x200 pixels, so cell (row, col) has its center at:
    # x = col * 200 + 100, y = HEADER_HEIGHT + row * 200 + 100
    for row in range(3):
        for col in range(3):
            mark = board[row][col]
            center_x = col * 200 + 100
            center_y = HEADER_HEIGHT + row * 200 + 100

            if mark == "O":
                pi.draw.circle(screen, O_COLOR, (center_x, center_y), 55, 7) #7 is weight(mota chikon)
            elif mark == "X":
                pi.draw.line(screen, X_COLOR,
                                  (center_x - 55, center_y - 55),
                                  (center_x + 55, center_y + 55), 7)
                pi.draw.line(screen, X_COLOR,
                                  (center_x + 55, center_y - 55),
                                  (center_x - 55, center_y + 55), 7)

def draw_win_line():
    # if someone won, draw a gold line through the winning 3 cells
    if len(winning_cells) == 3:
        start_row, start_col = winning_cells[0]
        end_row, end_col = winning_cells[2]
        start_pos = (start_col * 200 + 100, HEADER_HEIGHT + start_row * 200 + 100)
        end_pos = (end_col * 200 + 100, HEADER_HEIGHT + end_row * 200 + 100)
        pi.draw.line(screen, WIN_LINE_COLOR, start_pos, end_pos, 10)

def check_winner():
    # check the 3 rows
    for row in range(3):
        if board[row][0] == board[row][1] == board[row][2] != "":
            return board[row][0], [(row, 0), (row, 1), (row, 2)]
     # check the 3 columns
    for col in range(3):
        if board[0][col] == board[1][col] == board[2][col] != "":
            return board[0][col], [(0, col), (1, col), (2, col)]

    # check the 2 diagonals
    if board[0][0] == board[1][1] == board[2][2] != "":
        return board[0][0], [(0, 0), (1, 1), (2, 2)]
    if board[0][2] == board[1][1] == board[2][0] != "":
        return board[0][2], [(0, 2), (1, 1), (2, 0)]

    return None, []   # nobody has won yet

def board_is_full():
    for row in range(3):
        for col in range(3):
            if board[row][col] == "":
                return False
    return True

def find_winning_move(mark):
    # try 'mark' in every empty cell; if that move wins, return that cell
    for row in range(3):
        for col in range(3):
            if board[row][col] == "":
                board[row][col] = mark              # try the move
                result_mark, _ = check_winner()
                board[row][col] = ""                # undo the move
                if result_mark == mark:
                    return row, col
    return None

def computer_move():
    # 1) if the computer can win this turn, take that cell
    move = find_winning_move("O")
     # 2) otherwise, if the player is about to win, block that cell
    if move is None:
        move = find_winning_move("X")

    # 3) otherwise, just pick a random empty cell
    if move is None:
        empty_cells = []
        for row in range(3):
            for col in range(3):
                if board[row][col] == "":
                    empty_cells.append((row, col))
        if len(empty_cells) > 0:
            move = random.choice(empty_cells)
    if move is not None:
        row, col = move
        board[row][col] = "O"

def reset_game():
    global board, current_player, game_over, winner, winning_cells
    board = [["", "", ""], ["", "", ""], ["", "", ""]]
    current_player = "X"
    game_over = False
    winner = None
    winning_cells = []

def draw_button(rect, text, mouse_pos):
    color = BUTTON_HOVER_COLOR if rect.collidepoint(mouse_pos) else BUTTON_COLOR
    pi.draw.rect(screen, color, rect, border_radius=10)
    label = tiny_font.render(text, True, TEXT_COLOR)
    screen.blit(label, label.get_rect(center=rect.center))
def draw_menu():
    screen.blit(bg_image, (0, 0))

    #  animated (bouncing) title
    time_now = pi.time.get_ticks()        # milliseconds since the game started
    bounce = math.sin(time_now / 300) * 10  # smoothly oscillates between -10 and +10

    title = big_font.render("Tic Tac Toe", True, TIC_COLOUR)
    screen.blit(title, title.get_rect(center=(width / 2, 220 + bounce)))

    # small X and O signs below the title 
    SIGN_SIZE = 15
    sign_y = 300 
    positions = [width / 2 - 60, width / 2, width / 2 + 60]

    for i, cx in enumerate(positions):
        if i % 2 == 0:   # positions 0 and 2 → draw a small X
            pi.draw.line(screen, X_COLOR, (cx - SIGN_SIZE, sign_y - SIGN_SIZE), (cx + SIGN_SIZE, sign_y + SIGN_SIZE), 6)
            pi.draw.line(screen, X_COLOR, (cx + SIGN_SIZE, sign_y - SIGN_SIZE), (cx - SIGN_SIZE, sign_y + SIGN_SIZE), 6)
        else:             # position 1 → draw a small O
            pi.draw.circle(screen, O_COLOR, (cx, sign_y), 20, 8)

    mouse_pos = pi.mouse.get_pos()
    draw_button(pvp_button, "Player vs Player", mouse_pos)
    draw_button(pvc_button, "Player vs Computer", mouse_pos)

def draw_status():
    if game_over:
        if winner is not None:
            text = winner + " wins!"
        else:
            text = "It's a draw!"
    else:
        text = current_player + "'s turn"

    message = small_font.render(text, True, RS_COLOUR) #result colour
    screen.blit(message, message.get_rect(center=(width / 2, HEADER_HEIGHT / 2)))
def draw_end_bar():
    # only shown once the game has ended - lets the player pick their next move with the mouse
    if game_over:
        mouse_pos = pi.mouse.get_pos()
        draw_button(play_again_button, "Play Again", mouse_pos)
        draw_button(main_menu_button, "Main Menu", mouse_pos)
while running:
    for event in pi.event.get():
        if event.type == pi.QUIT:
            running = False

        if event.type == pi.MOUSEBUTTONDOWN:
            # ---- menu screen: waiting for the player to pick a mode ----
            if game_mode is None:
                if pvp_button.collidepoint(event.pos):
                    if HAS_SOUND:
                        click_sound.play()
                    game_mode = "PVP"
                elif pvc_button.collidepoint(event.pos):
                    if HAS_SOUND:
                        click_sound.play()
                    game_mode = "PVC"

            # ---- game has ended: only the end-of-game bar is clickable ----
            elif game_over:
                if play_again_button.collidepoint(event.pos):
                    if HAS_SOUND:
                        click_sound.play()
                    reset_game()
                elif main_menu_button.collidepoint(event.pos):
                    if HAS_SOUND:
                        click_sound.play()
                    reset_game()
                    game_mode = None

            #  game in progress: clicking a cell places a mark 
            else:
                mouse_x, mouse_y = event.pos
                if GRID_TOP <= mouse_y < GRID_BOTTOM:
                    col = mouse_x // 200
                    row = (mouse_y - HEADER_HEIGHT) // 200

                    if board[row][col] == "":
                        if HAS_SOUND:
                            click_sound.play()
                        board[row][col] = current_player
                        winner, winning_cells = check_winner()
                        if winner is not None:
                            if HAS_SOUND:
                                 win_sound.play()
                            game_over = True
                        elif board_is_full():
                            game_over = True
                        else:
                            if current_player == "X":
                                current_player = "O"
                            else:
                                current_player = "X"
                                # if playing against the computer, let it move right away
                        if game_mode == "PVC" and current_player == "O" and not game_over:
                            computer_move()
                            winner, winning_cells = check_winner()
                            if winner is not None:
                                if HAS_SOUND:
                                    win_sound.play()
                                game_over = True
                            elif board_is_full():
                                game_over = True
                            else:
                                current_player = "X"
     # drawing 
    if game_mode is None:
        draw_menu()
    else:
        screen.fill(IG_COLOUR)     # was: screen.fill(BG_COLOR)
        draw_lines()
        draw_marks()
        draw_win_line()
        draw_status()
        draw_dividers()
        draw_end_bar()

    pi.display.flip()
    clock.tick(60)
pi.quit()

