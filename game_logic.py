EMPTY = 0
BLACK = 1 # Player
WHITE = 2 # AI

# Directions: Up, Down, Left, Right, Diagonals
DIRECTIONS = [
    (-1, 0), (1, 0), (0, -1), (0, 1),
    (-1, -1), (-1, 1), (1, -1), (1, 1)
]

def create_board():
    board = [[EMPTY for _ in range(8)] for _ in range(8)]
    board[3][3] = WHITE
    board[3][4] = BLACK
    board[4][3] = BLACK
    board[4][4] = WHITE
    return board

def is_on_board(r, c):
    return 0 <= r < 8 and 0 <= c < 8

def get_flanked_pieces(board, player, r, c):
    """
    Returns a list of pieces that would be flipped if 'player' placed a piece at (r, c).
    If the list is empty, the move is invalid.
    """
    if board[r][c] != EMPTY:
        return []

    opponent = WHITE if player == BLACK else BLACK
    flanked = []

    for dr, dc in DIRECTIONS:
        nr, nc = r + dr, c + dc
        temp_flanked = []
        
        while is_on_board(nr, nc) and board[nr][nc] == opponent:
            temp_flanked.append((nr, nc))
            nr += dr
            nc += dc
            
        if is_on_board(nr, nc) and board[nr][nc] == player:
            flanked.extend(temp_flanked)

    return flanked

def is_valid_move(board, player, r, c):
    return len(get_flanked_pieces(board, player, r, c)) > 0

def get_valid_moves(board, player):
    moves = []
    for r in range(8):
        for c in range(8):
            if is_valid_move(board, player, r, c):
                moves.append((r, c))
    return moves

def make_move(board, player, r, c):
    """
    Applies a move to the board and flips the appropriate pieces.
    Returns a NEW board.
    """
    flanked = get_flanked_pieces(board, player, r, c)
    if not flanked:
        return board

    new_board = [row[:] for row in board]
    new_board[r][c] = player
    for fr, fc in flanked:
        new_board[fr][fc] = player
        
    return new_board

def count_pieces(board):
    black_count = 0
    white_count = 0
    for r in range(8):
        for c in range(8):
            if board[r][c] == BLACK:
                black_count += 1
            elif board[r][c] == WHITE:
                white_count += 1
    return black_count, white_count

def is_game_over(board):
    return len(get_valid_moves(board, BLACK)) == 0 and len(get_valid_moves(board, WHITE)) == 0

def get_winner(board):
    black, white = count_pieces(board)
    if black > white:
        return BLACK
    elif white > black:
        return WHITE
    return EMPTY
