import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "data" / "chess.db"


def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    return sqlite3.connect(DB_PATH)


def initialize_database():
    with connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS games (
                id INTEGER PRIMARY KEY,
                platform TEXT NOT NULL,
                username TEXT NOT NULL,
                url TEXT NOT NULL,
                time_class TEXT NOT NULL,
                pgn TEXT NOT NULL,
                white_player TEXT,
                black_player TEXT,
                end_time INTEGER,
                UNIQUE(platform, username, url)
            )
        """)


def save_games(username, games):
    records = []

    for game in games:
        records.append((
            "chesscom",
            username.lower(),
            game["url"],
            game["time_class"],
            game["pgn"],
            game["white"]["username"],
            game["black"]["username"],
            game["end_time"]
        ))

    with connect() as conn:
        conn.executemany("""
            INSERT INTO games (
                platform, username, url, time_class,
                pgn, white_player, black_player, end_time
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(platform, username, url) DO NOTHING
        """, records)


def count_games(username):
    with connect() as conn:
        result = conn.execute("""
            SELECT COUNT(*)
            FROM games
            WHERE platform = ? AND username = ?
        """, ("chesscom", username.lower()))

        return result.fetchone()[0]

def initialize_structure_table():
    with connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS pawn_structures (
                game_id INTEGER NOT NULL,
                ply INTEGER NOT NULL,
                white_pawns TEXT NOT NULL,
                black_pawns TEXT NOT NULL,
                PRIMARY KEY (game_id, ply),
                FOREIGN KEY (game_id) REFERENCES games(id)
            )
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_pawn_structure
            ON pawn_structures (white_pawns, black_pawns)
        """)