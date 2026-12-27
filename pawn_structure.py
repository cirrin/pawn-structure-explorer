import io
import chess
import chess.pgn


def get_pawn_structure(board):
    white = int(board.pieces(chess.PAWN, chess.WHITE))
    black = int(board.pieces(chess.PAWN, chess.BLACK))

    return f"{white:016x}", f"{black:016x}"


def structure_from_fen(fen):
    board = chess.Board.empty()
    board.set_board_fen(fen.strip().split()[0])

    return get_pawn_structure(board)


def extract_structures(pgn):
    game = chess.pgn.read_game(io.StringIO(pgn))

    if game is None or game.errors:
        raise ValueError("Invalid PGN")

    board = game.board()
    previous = get_pawn_structure(board)

    yield 0, previous

    for ply, move in enumerate(game.mainline_moves(), start=1):
        board.push(move)

        current = get_pawn_structure(board)

        if current != previous:
            yield ply, current

        previous = current


if __name__ == "__main__":
    pgn = "1. e4 e5 2. Nf3 Nc6 3. Bb5 a6 *"

    for ply, structure in extract_structures(pgn):
        print(f"Ply {ply}: {structure}")