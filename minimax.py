import time
from game_logic import BLACK, WHITE, get_valid_moves, make_move, is_game_over

class MinimaxAI:
    def __init__(self):
        self.nodes_evaluated = 0
        self.pruned_nodes = 0
        self.tree = {}

    def evaluate_state(self, board):
        black_pieces = sum(row.count(BLACK) for row in board)
        white_pieces = sum(row.count(WHITE) for row in board)
        piece_diff = white_pieces - black_pieces

        corners = [(0, 0), (0, 7), (7, 0), (7, 7)]
        black_corners = sum(1 for r, c in corners if board[r][c] == BLACK)
        white_corners = sum(1 for r, c in corners if board[r][c] == WHITE)
        corner_control = white_corners - black_corners

        black_mobility = len(get_valid_moves(board, BLACK))
        white_mobility = len(get_valid_moves(board, WHITE))
        mobility = white_mobility - black_mobility

        score = (piece_diff * 10) + (corner_control * 25) + (mobility * 5)
        return score

    def get_best_move(self, board, depth, use_alpha_beta):
        self.nodes_evaluated = 0
        self.pruned_nodes = 0
        self.tree = {
            "move": "Root",
            "score": None,
            "children": [],
            "pruned": False,
            "is_max": True
        }

        start_time = time.time()
        
        valid_moves = get_valid_moves(board, WHITE)
        if not valid_moves:
            return {
                "move": None,
                "score": 0,
                "nodes_evaluated": self.nodes_evaluated,
                "pruned_nodes": self.pruned_nodes,
                "execution_time": 0,
                "tree": self.tree
            }

        best_move = None
        best_score = float('-inf')

        for move in valid_moves:
            new_board = make_move(board, WHITE, move[0], move[1])
            self.nodes_evaluated += 1
            
            child_node = {
                "move": f"{chr(65+move[1])}{move[0]+1}",
                "score": None,
                "children": [],
                "pruned": False,
                "is_max": False
            }
            self.tree["children"].append(child_node)

            if use_alpha_beta:
                score = self.alpha_beta(new_board, depth - 1, float('-inf'), float('inf'), False, child_node, current_depth=1, max_log_depth=3)
            else:
                score = self.minimax(new_board, depth - 1, False, child_node, current_depth=1, max_log_depth=3)

            child_node["score"] = score

            if score > best_score:
                best_score = score
                best_move = move

        self.tree["score"] = best_score
        end_time = time.time()
        execution_time = int((end_time - start_time) * 1000)

        return {
            "move": best_move,
            "score": best_score,
            "nodes_evaluated": self.nodes_evaluated,
            "pruned_nodes": self.pruned_nodes,
            "execution_time": execution_time,
            "tree": self.tree
        }

    def minimax(self, board, depth, is_maximizing, node_log, current_depth, max_log_depth):
        if depth == 0 or is_game_over(board):
            return self.evaluate_state(board)

        player = WHITE if is_maximizing else BLACK
        valid_moves = get_valid_moves(board, player)

        if not valid_moves: 
            return self.minimax(board, depth - 1, not is_maximizing, node_log, current_depth, max_log_depth)

        if is_maximizing:
            best_score = float('-inf')
            for move in valid_moves:
                new_board = make_move(board, player, move[0], move[1])
                self.nodes_evaluated += 1
                
                child_node = {"children": []}
                if current_depth < max_log_depth:
                    child_node = {"move": f"{chr(65+move[1])}{move[0]+1}", "score": None, "children": [], "pruned": False, "is_max": False}
                    node_log["children"].append(child_node)
                
                score = self.minimax(new_board, depth - 1, False, child_node, current_depth + 1, max_log_depth)
                
                if current_depth < max_log_depth:
                    child_node["score"] = score
                
                best_score = max(best_score, score)
            return best_score
        else:
            best_score = float('inf')
            for move in valid_moves:
                new_board = make_move(board, player, move[0], move[1])
                self.nodes_evaluated += 1
                
                child_node = {"children": []}
                if current_depth < max_log_depth:
                    child_node = {"move": f"{chr(65+move[1])}{move[0]+1}", "score": None, "children": [], "pruned": False, "is_max": True}
                    node_log["children"].append(child_node)
                    
                score = self.minimax(new_board, depth - 1, True, child_node, current_depth + 1, max_log_depth)
                
                if current_depth < max_log_depth:
                    child_node["score"] = score
                
                best_score = min(best_score, score)
            return best_score

    def alpha_beta(self, board, depth, alpha, beta, is_maximizing, node_log, current_depth, max_log_depth):
        if depth == 0 or is_game_over(board):
            return self.evaluate_state(board)

        player = WHITE if is_maximizing else BLACK
        valid_moves = get_valid_moves(board, player)

        if not valid_moves:
            return self.alpha_beta(board, depth - 1, alpha, beta, not is_maximizing, node_log, current_depth, max_log_depth)

        if is_maximizing:
            best_score = float('-inf')
            for move in valid_moves:
                new_board = make_move(board, player, move[0], move[1])
                self.nodes_evaluated += 1
                
                child_node = {"children": []}
                if current_depth < max_log_depth:
                    child_node = {"move": f"{chr(65+move[1])}{move[0]+1}", "score": None, "children": [], "pruned": False, "is_max": False}
                    node_log["children"].append(child_node)
                    
                score = self.alpha_beta(new_board, depth - 1, alpha, beta, False, child_node, current_depth + 1, max_log_depth)
                
                if current_depth < max_log_depth:
                    child_node["score"] = score
                
                best_score = max(best_score, score)
                alpha = max(alpha, best_score)
                
                if beta <= alpha:
                    self.pruned_nodes += 1
                    if current_depth < max_log_depth:
                        node_log["children"].append({"move": "Pruned", "score": "...", "children": [], "pruned": True, "is_max": False})
                    break
            return best_score
        else:
            best_score = float('inf')
            for move in valid_moves:
                new_board = make_move(board, player, move[0], move[1])
                self.nodes_evaluated += 1
                
                child_node = {"children": []}
                if current_depth < max_log_depth:
                    child_node = {"move": f"{chr(65+move[1])}{move[0]+1}", "score": None, "children": [], "pruned": False, "is_max": True}
                    node_log["children"].append(child_node)
                    
                score = self.alpha_beta(new_board, depth - 1, alpha, beta, True, child_node, current_depth + 1, max_log_depth)
                
                if current_depth < max_log_depth:
                    child_node["score"] = score
                
                best_score = min(best_score, score)
                beta = min(beta, best_score)
                
                if beta <= alpha:
                    self.pruned_nodes += 1
                    if current_depth < max_log_depth:
                        node_log["children"].append({"move": "Pruned", "score": "...", "children": [], "pruned": True, "is_max": True})
                    break
            return best_score
