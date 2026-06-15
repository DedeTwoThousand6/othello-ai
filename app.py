from flask import Flask, render_template, request, jsonify, session
import secrets
from game_logic import create_board, make_move, is_valid_move, get_valid_moves, is_game_over, get_winner, count_pieces, BLACK, WHITE
from minimax import MinimaxAI

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/start-game', methods=['POST'])
def start_game():
    session['board'] = create_board()
    session['current_turn'] = BLACK
    return jsonify({"status": "success", "board": session['board']})

@app.route('/make-move', methods=['POST'])
def make_player_move():
    if 'board' not in session:
        session['board'] = create_board()
        session['current_turn'] = BLACK

    board = session['board']
    data = request.json
    row = data.get('row')
    col = data.get('col')
    
    settings = data.get('settings', {})
    algorithm = settings.get('algorithm', 'alphabeta')
    use_alpha_beta = (algorithm == 'alphabeta')
    depth = int(settings.get('depth', 3))

    # 1. Player Move
    if row is not None and col is not None:
        if not is_valid_move(board, BLACK, row, col):
            return jsonify({"error": "Invalid move"}), 400
        board = make_move(board, BLACK, row, col)

    # 2. Check if AI has valid moves
    ai_has_moves = len(get_valid_moves(board, WHITE)) > 0
    player_has_moves = len(get_valid_moves(board, BLACK)) > 0

    ai_move_result = None
    ai_stats = {
        "nodes_evaluated": 0,
        "pruned_nodes": 0,
        "execution_time": 0,
        "tree": {}
    }
    
    current_turn = WHITE if ai_has_moves else (BLACK if player_has_moves else None)

    # 3. AI Turn
    if current_turn == WHITE:
        ai = MinimaxAI()
        result = ai.get_best_move(board, depth, use_alpha_beta)
        
        best_move = result["move"]
        if best_move:
            board = make_move(board, WHITE, best_move[0], best_move[1])
            ai_move_result = {"row": best_move[0], "col": best_move[1]}
            ai_stats = result
            
        # Check if player has moves after AI
        if len(get_valid_moves(board, BLACK)) > 0:
            current_turn = BLACK
        elif len(get_valid_moves(board, WHITE)) > 0:
            current_turn = WHITE # AI gets to go again if player has no moves
        else:
            current_turn = None # Game over
            
    # If the player made a move, and AI had no moves, but player has moves, it goes back to player.
    # Handled by the flow above (current_turn stays BLACK).

    session['board'] = board
    
    game_over = is_game_over(board)
    winner = None
    if game_over:
        winner_code = get_winner(board)
        if winner_code == BLACK: winner = "Black"
        elif winner_code == WHITE: winner = "White"
        else: winner = "Tie"

    black_count, white_count = count_pieces(board)

    return jsonify({
        "board": board,
        "current_turn": current_turn,
        "ai_move": ai_move_result,
        "nodes_evaluated": ai_stats["nodes_evaluated"],
        "pruned_nodes": ai_stats["pruned_nodes"],
        "execution_time": ai_stats["execution_time"],
        "tree": ai_stats["tree"],
        "winner": winner,
        "black_count": black_count,
        "white_count": white_count,
        "valid_moves_black": get_valid_moves(board, BLACK) if current_turn == BLACK else []
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)
