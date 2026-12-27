from database import connect, initialize_structure_table
from pawn_structure import extract_structures


def index_games(username):
    initialize_structure_table()

    with connect() as conn:
        games = conn.execute("""
            SELECT id, pgn
            FROM games
            WHERE username = ?
            AND platform = 'chesscom'
            AND NOT EXISTS (
                SELECT 1
                FROM pawn_structures
                WHERE pawn_structures.game_id = games.id
            )
        """, (username.lower(),)).fetchall()

        print(f"Found {len(games)} games to index.")

        total_structures = 0
        failed_games = 0

        for i, (game_id, pgn) in enumerate(games, start=1):
            try:
                records = [
                    (game_id, ply, white, black)
                    for ply, (white, black)
                    in extract_structures(pgn)
                ]

            except ValueError:
                print(f"Unable to process game {game_id}")
                failed_games += 1
                continue

            conn.executemany("""
                INSERT INTO pawn_structures (
                    game_id, ply, white_pawns, black_pawns
                )
                VALUES (?, ?, ?, ?)
            """, records)

            total_structures += len(records)

            if i % 100 == 0 or i == len(games):
                print(f"Processed {i}/{len(games)} games")

    print(f"\nSuccessfully indexed {len(games) - failed_games} games.")
    print(f"Stored {total_structures} pawn structures.")
    print(f"Failed games: {failed_games}")


if __name__ == "__main__":
    username = input("Enter your Chess.com username: ").strip()

    index_games(username)