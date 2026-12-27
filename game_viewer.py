import io
import chess.pgn

from database import connect


def get_position(game_id, ply):
    with connect() as conn:
        result = conn.execute("""
            SELECT pgn
            FROM games
            WHERE id = ?
        """, (game_id,)).fetchone()

    if result is None:
        raise ValueError("Game not found")

    if ply < 0:
        raise ValueError("Invalid ply")

    game = chess.pgn.read_game(io.StringIO(result[0]))
    board = game.board()

    moves = list(game.mainline_moves())

    if ply > len(moves):
        raise ValueError("Invalid ply")

    for move in moves[:ply]:
        board.push(move)

    return board