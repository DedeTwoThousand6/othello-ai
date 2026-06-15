let currentBoard = [];
let isPlayerTurn = false;
let validMoves = [];
let boardInitialized = false;

document.addEventListener('DOMContentLoaded', () => {
    initGame();
    
    document.getElementById('restart-btn').addEventListener('click', initGame);
    document.getElementById('modal-restart-btn').addEventListener('click', () => {
        document.getElementById('game-over-modal').classList.add('hidden');
        initGame();
    });
});

function initBoardDOM() {
    const boardEl = document.getElementById('othello-board');
    boardEl.innerHTML = '';
    for (let r = 0; r < 8; r++) {
        for (let c = 0; c < 8; c++) {
            const cell = document.createElement('div');
            cell.className = 'cell';
            cell.dataset.r = r;
            cell.dataset.c = c;
            boardEl.appendChild(cell);
        }
    }
    boardInitialized = true;
}

async function initGame() {
    if (!boardInitialized) initBoardDOM();
    
    try {
        const response = await fetch('/start-game', { method: 'POST' });
        const data = await response.json();
        currentBoard = data.board;
        // In Othello, Black (Player) always starts
        isPlayerTurn = true;
        validMoves = getValidMovesClientSide(currentBoard, 1); // 1 is Black
        
        // Full wipe for restart
        const cells = document.querySelectorAll('.cell');
        cells.forEach(c => {
            c.innerHTML = '';
            c.className = 'cell';
        });

        updateBoardUI(null, true);
        updateStatsUI(2, 2, 'Black');
        resetAnalysisPanel();
    } catch (e) {
        console.error("Failed to start game", e);
    }
}

function updateBoardUI(lastAiMove = null, isInit = false) {
    for (let r = 0; r < 8; r++) {
        for (let c = 0; c < 8; c++) {
            const cell = document.querySelector(`.cell[data-r="${r}"][data-c="${c}"]`);
            
            // Clean up highlights
            cell.classList.remove('last-move');
            cell.classList.remove('valid-move');
            
            // Highlight last AI move
            if (lastAiMove && lastAiMove.row === r && lastAiMove.col === c) {
                cell.classList.add('last-move');
            }

            const val = currentBoard[r][c];
            let pieceContainer = cell.querySelector('.piece-container');
            
            if (val !== 0) {
                if (!pieceContainer) {
                    // New piece placed!
                    pieceContainer = document.createElement('div');
                    pieceContainer.className = 'piece-container';
                    
                    const piece = document.createElement('div');
                    piece.className = `piece ${val === 1 ? 'black' : 'white'}`;
                    
                    if (!isInit) pieceContainer.classList.add('anim-drop');
                    
                    const blackSide = document.createElement('div');
                    blackSide.className = 'piece-side black-side';
                    const whiteSide = document.createElement('div');
                    whiteSide.className = 'piece-side white-side';
                    
                    piece.appendChild(blackSide);
                    piece.appendChild(whiteSide);
                    pieceContainer.appendChild(piece);
                    cell.appendChild(pieceContainer);
                } else {
                    // Piece exists, check if it needs to flip
                    const piece = pieceContainer.querySelector('.piece');
                    const currentClass = val === 1 ? 'black' : 'white';
                    if (!piece.classList.contains(currentClass)) {
                        piece.className = `piece ${currentClass}`; // CSS Transition handles the 3D flip!
                    }
                }
            } else if (pieceContainer) {
                // Should not happen in standard Othello unless restarting
                cell.removeChild(pieceContainer);
            }
            
            // Draw valid move indicator
            if (isPlayerTurn) {
                const isValid = validMoves.some(m => m[0] === r && m[1] === c);
                if (isValid) {
                    cell.classList.add('valid-move');
                    // Ensure single event listener
                    cell.onclick = () => makePlayerMove(r, c);
                } else {
                    cell.onclick = null;
                }
            } else {
                cell.onclick = null;
            }
        }
    }
}

function getValidMovesClientSide(board, player) {
    const directions = [ [-1,0], [1,0], [0,-1], [0,1], [-1,-1], [-1,1], [1,-1], [1,1] ];
    const opponent = player === 1 ? 2 : 1;
    let moves = [];
    
    for (let r=0; r<8; r++) {
        for (let c=0; c<8; c++) {
            if (board[r][c] !== 0) continue;
            let isValid = false;
            for (let d of directions) {
                let nr = r + d[0], nc = c + d[1];
                let foundOpponent = false;
                while (nr >= 0 && nr < 8 && nc >= 0 && nc < 8 && board[nr][nc] === opponent) {
                    foundOpponent = true;
                    nr += d[0]; nc += d[1];
                }
                if (foundOpponent && nr >= 0 && nr < 8 && nc >= 0 && nc < 8 && board[nr][nc] === player) {
                    isValid = true;
                    break;
                }
            }
            if (isValid) moves.push([r,c]);
        }
    }
    return moves;
}

async function makePlayerMove(row, col) {
    if (!isPlayerTurn && row !== null) return;
    isPlayerTurn = false;
    
    if (row !== null && col !== null) {
        // Optimistically place the piece
        currentBoard[row][col] = 1;
        updateBoardUI(); // Show drop animation immediately for player
    }
    
    const algorithm = document.getElementById('algo-select').value;
    const depth = document.getElementById('depth-select').value;
    
    document.getElementById('turn-indicator').textContent = "AI is calculating...";
    document.getElementById('turn-indicator').style.color = "var(--text-muted)";

    try {
        const response = await fetch('/make-move', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ row: row, col: col, settings: { algorithm, depth } })
        });
        
        const data = await response.json();
        if (data.error) {
            alert(data.error);
            isPlayerTurn = true;
            return;
        }
        
        currentBoard = data.board;
        validMoves = data.valid_moves_black || [];
        isPlayerTurn = data.current_turn === 1; // 1 is Black
        
        let turnText = "Game Over";
        let turnColor = "var(--gold)";
        if (data.current_turn === 1) { turnText = "Black's Turn"; turnColor = "var(--text-main)"; }
        else if (data.current_turn === 2) { turnText = "White's Turn"; turnColor = "var(--text-muted)"; }
        
        document.getElementById('turn-indicator').textContent = turnText;
        document.getElementById('turn-indicator').style.color = turnColor;
        
        updateBoardUI(data.ai_move);
        updateStatsUI(data.black_count, data.white_count);
        updateAnalysisPanel(data);

        if (data.winner) {
            setTimeout(() => showGameOver(data.winner), 1000); // Wait for flips to finish
        } else if (!isPlayerTurn && data.current_turn === 2) {
            // Player had no valid moves, skip turn to AI
            setTimeout(() => makePlayerMove(null, null), 1000);
        }

    } catch (e) {
        console.error(e);
        isPlayerTurn = true;
    }
}

function updateStatsUI(b, w) {
    document.getElementById('score-black').textContent = b;
    document.getElementById('score-white').textContent = w;
    
    document.querySelector('.black-score').classList.toggle('active', isPlayerTurn);
    document.querySelector('.white-score').classList.toggle('active', !isPlayerTurn);
}

function updateAnalysisPanel(data) {
    document.getElementById('stat-nodes').textContent = data.nodes_evaluated;
    document.getElementById('stat-pruned').textContent = data.pruned_nodes;
    document.getElementById('stat-time').textContent = `${data.execution_time} ms`;
    
    if (data.ai_move) {
        const moveStr = `${String.fromCharCode(65 + data.ai_move.col)}${data.ai_move.row + 1}`;
        document.getElementById('best-move').textContent = moveStr;
        document.getElementById('best-score').textContent = data.tree.score > 0 ? `+${data.tree.score}` : data.tree.score;
    }

    // Render Tree
    const treeContainer = document.getElementById('tree-container');
    treeContainer.innerHTML = '';
    
    if (data.tree && data.tree.children && data.tree.children.length > 0) {
        const rootUl = renderTreeNode(data.tree);
        rootUl.classList.add('root-ul');
        treeContainer.appendChild(rootUl);
    } else {
        treeContainer.innerHTML = '<p class="empty-state">No tree generated.</p>';
    }
}

function renderTreeNode(node) {
    const ul = document.createElement('ul');
    ul.className = 'tree-ul';
    
    for (let child of node.children) {
        const li = document.createElement('li');
        li.className = 'tree-li';
        
        const item = document.createElement('div');
        item.className = 'node-item';
        
        if (child.pruned) {
            item.innerHTML = `<span class="node-pruned">Pruned Branch</span>`;
        } else {
            const playerType = child.is_max ? 'node-max' : 'node-min';
            item.innerHTML = `Move: <span class="${playerType}">${child.move}</span> <span class="node-score">[Eval: ${child.score !== null ? child.score : '?'}]</span>`;
        }
        
        li.appendChild(item);
        
        if (child.children && child.children.length > 0) {
            li.appendChild(renderTreeNode(child));
        }
        ul.appendChild(li);
    }
    return ul;
}

function resetAnalysisPanel() {
    document.getElementById('stat-nodes').textContent = '0';
    document.getElementById('stat-pruned').textContent = '0';
    document.getElementById('stat-time').textContent = '0 ms';
    document.getElementById('best-move').textContent = '-';
    document.getElementById('best-score').textContent = '-';
    document.getElementById('tree-container').innerHTML = '<p class="empty-state">Awaiting AI calculations...</p>';
}

function showGameOver(winner) {
    const modal = document.getElementById('game-over-modal');
    const text = document.getElementById('winner-text');
    if (winner === 'Tie') {
        text.textContent = "Match Tied";
        text.style.color = "var(--text-main)";
    } else {
        text.textContent = `${winner} Wins`;
        text.style.color = winner === 'Black' ? "var(--text-main)" : "var(--gold)";
    }
    modal.classList.remove('hidden');
}
