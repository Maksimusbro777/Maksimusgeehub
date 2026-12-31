from telebot import types

# Хранилище игр (chat_id -> board)
games = {}

def create_board():
    return [" "] * 9

def get_keyboard(board):
    markup = types.InlineKeyboardMarkup(row_width=3)
    buttons = []
    for i in range(9):
        text = board[i] if board[i] != " " else "➖"
        buttons.append(types.InlineKeyboardButton(text, callback_data=f"ttt_{i}"))
    markup.add(*buttons)
    return markup

def check_win(board):
    win_coords = [
        (0, 1, 2), (3, 4, 5), (6, 7, 8), # Горизонтали
        (0, 3, 6), (1, 4, 7), (2, 5, 8), # Вертикали
        (0, 4, 8), (2, 4, 6)             # Диагонали
    ]
    for a, b, c in win_coords:
        if board[a] == board[b] == board[c] and board[a] != " ":
            return board[a]
    if " " not in board:
        return "Draw"
    return None

def make_move(board, index, player):
    if board[index] == " ":
        board[index] = player
        return True
    return False
