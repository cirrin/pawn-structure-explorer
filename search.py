from database import connect
from pawn_structure import structure_from_fen
from game_viewer import get_position
from game_stats import get_statistics


def search_games(
    username,
    fen,
    exact=False,
    time_classes=None,
    player_color=None
):
    query_white, query_black = structure_from_fen(fen)

    sql = """
        SELECT
            games.id,
            games.url,
            games.time_class,
            games.white_player,
            games.black_player,
            pawn_structures.ply,
            pawn_structures.white_pawns,
            pawn_structures.black_pawns

        FROM pawn_structures
        JOIN games
            ON pawn_structures.game_id = games.id

        WHERE games.username = ?
        AND games.platform = 'chesscom'
    """

    params = [username.lower()]

    if time_classes is not None:
        if not time_classes:
            return []

        placeholders = ", ".join(
            "?" for _ in time_classes
        )

        sql += f" AND games.time_class IN ({placeholders})"
        params.extend(time_classes)

    if player_color == "white":
        sql += " AND LOWER(games.white_player) = ?"
        params.append(username.lower())

    elif player_color == "black":
        sql += " AND LOWER(games.black_player) = ?"
        params.append(username.lower())

    if exact:
        sql += """
            AND pawn_structures.white_pawns = ?
            AND pawn_structures.black_pawns = ?
        """
        params.extend([query_white, query_black])

    sql += " ORDER BY games.id, pawn_structures.ply"

    required_white = int(query_white, 16)
    required_black = int(query_black, 16)

    results = []
    seen_games = set()

    with connect() as conn:
        rows = conn.execute(sql, params)

        for row in rows:
            (
                game_id,
                url,
                time_class,
                white_player,
                black_player,
                ply,
                white_pawns,
                black_pawns
            ) = row

            if game_id in seen_games:
                continue

            if not exact:
                white = int(white_pawns, 16)
                black = int(black_pawns, 16)

                if (white & required_white) != required_white:
                    continue

                if (black & required_black) != required_black:
                    continue

            results.append({
                "game_id": game_id,
                "url": url,
                "time_class": time_class,
                "white": white_player,
                "black": black_player,
                "ply": ply
            })

            seen_games.add(game_id)

    return results


if __name__ == "__main__":
    username = input("Enter your Chess.com username: ").strip()

    fen = input("Enter FEN: ").strip()

    mode = input("Exact or partial search? (e/p): ").strip().lower()

    time_input = input(
        "Time controls (comma-separated, blank for all): "
    ).strip().lower()

    time_classes = (
        [item.strip() for item in time_input.split(",")]
        if time_input else None
    )

    color_input = input(
        "Your color (white/black, blank for either): "
    ).strip().lower()

    player_color = color_input if color_input else None

    results = search_games(
        username,
        fen,
        exact=(mode == "e"),
        time_classes=time_classes,
        player_color=player_color
    )

    print(f"\nFound {len(results)} matching games.\n")

    stats = get_statistics(results, username)

    print("Performance Statistics")
    print("----------------------")
    print(f"Wins: {stats['wins']}")
    print(f"Draws: {stats['draws']}")
    print(f"Losses: {stats['losses']}")
    print(f"Unknown results: {stats['unknown']}")
    print(f"Win rate: {stats['win_rate']:.2f}%")
    print(f"Score rate: {stats['score_rate']:.2f}%")
    print()

    for game in results[:10]:
        board = get_position(game["game_id"], game["ply"])

        print(f"{game['white']} vs {game['black']}")
        print(f"Type: {game['time_class']}")
        print(f"First matching ply: {game['ply']}")
        print(f"URL: {game['url']}")
        print(f"Position FEN: {board.fen()}")
        print()
        print(board)
        print()