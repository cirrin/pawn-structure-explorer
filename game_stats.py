import io
import chess.pgn

from database import connect


def get_statistics(games, username):
    stats = {
        "wins": 0,
        "draws": 0,
        "losses": 0,
        "unknown": 0
    }

    username = username.lower()

    with connect() as conn:
        for game in games:
            row = conn.execute("""
                SELECT pgn
                FROM games
                WHERE id = ?
            """, (game["game_id"],)).fetchone()

            headers = chess.pgn.read_headers(
                io.StringIO(row[0])
            )

            result = headers.get("Result", "*") if headers else "*"

            is_white = game["white"].lower() == username
            is_black = game["black"].lower() == username

            if not is_white and not is_black:
                stats["unknown"] += 1

            elif result == "1/2-1/2":
                stats["draws"] += 1

            elif result == "1-0":
                if is_white:
                    stats["wins"] += 1
                else:
                    stats["losses"] += 1

            elif result == "0-1":
                if is_black:
                    stats["wins"] += 1
                else:
                    stats["losses"] += 1

            else:
                stats["unknown"] += 1

    total = stats["wins"] + stats["draws"] + stats["losses"]

    stats["win_rate"] = (
        stats["wins"] / total * 100 if total else 0
    )

    stats["score_rate"] = (
        (stats["wins"] + 0.5 * stats["draws"]) / total * 100
        if total else 0
    )

    return stats