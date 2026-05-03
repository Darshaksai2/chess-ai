"""
Chess AI - Flask Web Application
Author: (your name)
"""

from flask import Flask, render_template, request, jsonify, session
from flask_cors import CORS
import chess
import chess.svg
import json
import os
from chess_engine import get_best_move, evaluate_board
from gemini_agent import get_gemini_commentary, get_gemini_hint, get_game_analysis

app = Flask(__name__)
app.secret_key = os.urandom(24)
CORS(app)

# In-memory game state (per session)
games = {}


def get_game(session_id):
    if session_id not in games:
        games[session_id] = {
            "board": chess.Board(),
            "moves_history": [],
            "move_number": 1,
            "player_color": chess.WHITE,
        }
    return games[session_id]


def board_to_dict(board):
    """Convert chess board to a dict the frontend can use."""
    pieces = {}
    for square in chess.SQUARES:
        piece = board.piece_at(square)
        if piece:
            col = chess.square_file(square)
            row = 7 - chess.square_rank(square)
            key = f"{row},{col}"
            pieces[key] = {
                "type": piece.piece_type,
                "color": "white" if piece.color == chess.WHITE else "black",
                "symbol": piece.symbol(),
            }
    return pieces


def get_game_status(board):
    if board.is_checkmate():
        winner = "Black" if board.turn == chess.WHITE else "White"
        return f"checkmate_{winner.lower()}"
    if board.is_stalemate():
        return "stalemate"
    if board.is_insufficient_material():
        return "insufficient_material"
    if board.is_check():
        return "check"
    return "ongoing"


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/new_game", methods=["POST"])
def new_game():
    data = request.json or {}
    player_color_str = data.get("player_color", "white")
    session_id = request.headers.get("X-Session-ID", "default")

    board = chess.Board()
    games[session_id] = {
        "board": board,
        "moves_history": [],
        "move_number": 1,
        "player_color": chess.WHITE if player_color_str == "white" else chess.BLACK,
    }

    response = {
        "success": True,
        "board": board_to_dict(board),
        "fen": board.fen(),
        "status": "ongoing",
        "turn": "white",
        "player_color": player_color_str,
    }

    # If player chose black, AI plays first
    if player_color_str == "black":
        game = games[session_id]
        ai_move = get_best_move(board, depth=3)
        if ai_move:
            san = board.san(ai_move)
            board.push(ai_move)
            game["moves_history"].append(san)
            response["board"] = board_to_dict(board)
            response["fen"] = board.fen()
            response["ai_move"] = ai_move.uci()
            response["turn"] = "black"

    return jsonify(response)


@app.route("/api/move", methods=["POST"])
def make_move():
    data = request.json
    session_id = request.headers.get("X-Session-ID", "default")
    uci_move = data.get("move")

    if not uci_move:
        return jsonify({"error": "No move provided"}), 400

    game = get_game(session_id)
    board = game["board"]

    try:
        move = chess.Move.from_uci(uci_move)
        if move not in board.legal_moves:
            return jsonify({"error": "Illegal move"}), 400

        # Player makes their move
        san = board.san(move)
        board.push(move)
        game["moves_history"].append(san)
        game["move_number"] += 1

        status = get_game_status(board)
        response = {
            "success": True,
            "board": board_to_dict(board),
            "fen": board.fen(),
            "status": status,
            "turn": "black" if board.turn == chess.BLACK else "white",
            "player_move": san,
        }

        # Check if game is over after player move
        if status.startswith("checkmate") or status in ("stalemate", "insufficient_material"):
            analysis = get_game_analysis(game["moves_history"], status)
            commentary = get_gemini_commentary(board.fen(), san, game["move_number"], status)
            response["commentary"] = commentary
            response["analysis"] = analysis
            return jsonify(response)

        # AI makes its move
        ai_move = get_best_move(board, depth=3)
        if ai_move:
            ai_san = board.san(ai_move)
            board.push(ai_move)
            game["moves_history"].append(ai_san)
            game["move_number"] += 1

            status = get_game_status(board)
            commentary = get_gemini_commentary(
                board.fen(), f"{san} → {ai_san}", game["move_number"], status
            )

            response["board"] = board_to_dict(board)
            response["fen"] = board.fen()
            response["status"] = status
            response["turn"] = "white" if board.turn == chess.WHITE else "black"
            response["ai_move"] = ai_move.uci()
            response["ai_move_san"] = ai_san
            response["commentary"] = commentary
            response["eval"] = evaluate_board(board)

            if status.startswith("checkmate") or status in ("stalemate", "insufficient_material"):
                analysis = get_game_analysis(game["moves_history"], status)
                response["analysis"] = analysis

        return jsonify(response)

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/legal_moves", methods=["POST"])
def legal_moves():
    data = request.json
    session_id = request.headers.get("X-Session-ID", "default")
    square_str = data.get("square")

    game = get_game(session_id)
    board = game["board"]

    try:
        square = chess.parse_square(square_str)
        moves = [
            m.uci() for m in board.legal_moves if m.from_square == square
        ]
        return jsonify({"moves": moves})
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/hint", methods=["POST"])
def get_hint():
    session_id = request.headers.get("X-Session-ID", "default")
    game = get_game(session_id)
    board = game["board"]
    color = "white" if game["player_color"] == chess.WHITE else "black"
    hint = get_gemini_hint(board.fen(), color)
    return jsonify({"hint": hint})


@app.route("/api/undo", methods=["POST"])
def undo_move():
    session_id = request.headers.get("X-Session-ID", "default")
    game = get_game(session_id)
    board = game["board"]

    # Undo both AI and player move
    try:
        if len(board.move_stack) >= 2:
            board.pop()
            board.pop()
            if game["moves_history"]:
                game["moves_history"].pop()
            if game["moves_history"]:
                game["moves_history"].pop()
            game["move_number"] = max(1, game["move_number"] - 2)
        elif len(board.move_stack) == 1:
            board.pop()
            if game["moves_history"]:
                game["moves_history"].pop()

        return jsonify({
            "success": True,
            "board": board_to_dict(board),
            "fen": board.fen(),
            "status": get_game_status(board),
            "turn": "white" if board.turn == chess.WHITE else "black",
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/moves_history", methods=["GET"])
def moves_history():
    session_id = request.headers.get("X-Session-ID", "default")
    game = get_game(session_id)
    return jsonify({"history": game["moves_history"]})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
