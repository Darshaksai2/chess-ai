# ♔ Chess AI — Gemini + Minimax Engine

A fully custom chess application powered by Google Gemini for live commentary and coaching, with a hand-built Minimax engine with Alpha-Beta Pruning for strong AI play.

## Features

- **Minimax AI Engine** — Depth-3 search with Alpha-Beta pruning and move ordering (MVV-LVA)
- **Positional Evaluation** — Piece-square tables for all pieces (pawn, knight, bishop, rook, queen, king)
- **Gemini Integration** — Live move commentary, strategic hints, and post-game analysis
- **Play as White or Black** — AI automatically plays the opposite color
- **Move Highlighting** — Click a piece to see all legal moves
- **Undo Move** — Take back your last move
- **Move History** — Full game notation in the sidebar
- **Position Evaluator** — Visual eval bar showing who's winning
- **Game Over Analysis** — Gemini analyzes the completed game

## Tech Stack

| Layer | Tech |
|-------|------|
| Backend | Python + Flask |
| Chess Logic | `python-chess` library |
| AI Engine | Custom Minimax + Alpha-Beta Pruning |
| Commentary | Google Gemini 1.5 Flash |
| Frontend | Vanilla HTML/CSS/JS |

## Setup

### 1. Clone the repository
```bash
git clone https://github.com/yourusername/chess-ai.git
cd chess-ai
```

### 2. Create a virtual environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Gemini API Key
```bash
cp .env.example .env
```
Edit `.env` and add your Gemini API key:
```
GEMINI_API_KEY=your_key_here
```
Get a free key at: https://aistudio.google.com/app/apikey

> **Note:** The app works without a Gemini key — you just won't get AI commentary/hints.

### 5. Run the app
```bash
python app.py
```

Open your browser at `http://localhost:5000`

## How the Minimax Engine Works

The AI uses the classic **Minimax algorithm** with **Alpha-Beta Pruning**:

1. **Search** — Explores all possible moves up to depth 3
2. **Evaluate** — Scores each position using:
   - Material count (pawn=100, knight=320, bishop=330, rook=500, queen=900)
   - Piece-square tables (positional bonuses for each piece type)
3. **Prune** — Alpha-Beta cuts off branches that can't improve the result
4. **Order Moves** — Captures and checks are searched first (MVV-LVA heuristic)

## Project Structure

```
chess-ai/
├── app.py              # Flask web server & API routes
├── chess_engine.py     # Minimax AI engine
├── gemini_agent.py     # Gemini API integration
├── templates/
│   └── index.html      # Frontend UI
├── requirements.txt
├── .env.example
└── README.md
```

## License

MIT — built from scratch.
