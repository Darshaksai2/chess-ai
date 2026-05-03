"""
Gemini AI Agent for Chess Commentary & Analysis
Author: (your name)
"""

import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

# Configure Gemini
api_key = os.getenv("GEMINI_API_KEY")
if api_key:
    genai.configure(api_key=api_key)


def get_gemini_commentary(board_fen, last_move, move_number, game_status):
    """
    Ask Gemini to provide live chess commentary for the current position.
    Returns a commentary string.
    """
    if not api_key:
        return "Gemini API key not set. Add GEMINI_API_KEY to your .env file."

    try:
        model = genai.GenerativeModel("gemini-2.0-flash")

        prompt = f"""You are an enthusiastic chess commentator. 
        
Current game state:
- Move number: {move_number}
- Last move played: {last_move}
- Board position (FEN): {board_fen}
- Game status: {game_status}

Give a short, exciting commentary (2-3 sentences max) about the last move and current position. 
Be dramatic and insightful like a real chess commentator. Mention any threats, tactics, or strategic themes.
If the game is over, give a brief summary."""

        response = model.generate_content(prompt)
        return response.text.strip()

    except Exception as e:
        return f"Commentary unavailable: {str(e)}"


def get_gemini_hint(board_fen, player_color):
    """
    Ask Gemini for a strategic hint for the human player.
    """
    if not api_key:
        return "Add your GEMINI_API_KEY to get AI hints!"

    try:
        model = genai.GenerativeModel("gemini-2.0-flash")

        prompt = f"""You are a chess coach helping a {player_color} player.

Current board (FEN): {board_fen}

Give ONE short strategic hint (1-2 sentences) for the {player_color} player.
Don't give the exact move, just a strategic direction or idea.
Be encouraging and clear."""

        response = model.generate_content(prompt)
        return response.text.strip()

    except Exception as e:
        return f"Hint unavailable: {str(e)}"


def get_game_analysis(moves_history, winner):
    """
    Ask Gemini to analyze the completed game.
    """
    if not api_key:
        return "Add your GEMINI_API_KEY for game analysis!"

    try:
        model = genai.GenerativeModel("gemini-2.0-flash")

        moves_str = ", ".join(moves_history[-10:]) if moves_history else "No moves"

        prompt = f"""You are a chess analyst. A game just ended.

Result: {winner}
Last 10 moves: {moves_str}
Total moves played: {len(moves_history)}

Write a brief (3-4 sentences) post-game analysis. Mention the result, 
how the game progressed, and one key lesson from this game."""

        response = model.generate_content(prompt)
        return response.text.strip()

    except Exception as e:
        return f"Analysis unavailable: {str(e)}"
