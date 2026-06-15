# Othello AI Arena

Othello AI Arena is an interactive web application that simulates the classic Othello (Reversi) board game, featuring a custom-built Artificial Intelligence opponent.

This project was built from scratch without the use of external AI libraries. It serves as an educational demonstration of Adversarial Search algorithms in Game Theory.

## Features

- **Standard Othello Rules**: 8x8 Board, standard flip mechanics.
- **Human vs AI**: Play as Black against the AI (White).
- **Minimax Algorithm**: A complete implementation of the Minimax decision rule.
- **Alpha-Beta Pruning**: An optimized version of Minimax that prunes unpromising branches, significantly reducing the number of evaluated nodes.
- **Dynamic Heuristic Evaluation**: The AI evaluates board states based on:
  - Piece Difference (Weight: 10)
  - Corner Control (Weight: 25)
  - Mobility (Weight: 5)
- **AI Analysis Dashboard**: Real-time statistics including Nodes Evaluated, Pruned Nodes, Execution Time, and a Tree Visualization of the AI's decision process up to 3 levels deep.
- **Modern UI**: Dark mode, Glassmorphism, and responsive layout.

## Project Structure

```
othello-ai/
├── app.py               # Flask backend and route definitions
├── game_logic.py        # Core Othello rules (valid moves, flipping pieces)
├── minimax.py           # Minimax and Alpha-Beta algorithms
├── requirements.txt     # Python dependencies
├── README.md            # Project documentation
├── templates/
│   └── index.html       # Main HTML layout
└── static/
    ├── css/
    │   └── style.css    # UI styling and animations
    └── js/
        └── main.js      # Frontend logic, API requests, and Tree rendering
```

## Setup & Installation

1. Ensure you have Python 3.x installed.
2. Navigate to the project directory:
   ```bash
   cd othello-ai
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the application:
   ```bash
   python app.py
   ```
5. Open your web browser and go to `http://localhost:5000`.

## How to Play

1. Click on any valid cell (highlighted with a green dot) to place your Black piece.
2. The AI will immediately calculate its best move based on the selected Algorithm and Search Depth.
3. Observe the **Performance Stats** and **AI Analysis** panels to see how the AI made its decision. Pruned nodes in the tree are marked in red.
4. The game ends when the board is full or neither player can make a valid move. The player with the most pieces wins!

---
*Built for educational purposes demonstrating Artificial Intelligence concepts.*
