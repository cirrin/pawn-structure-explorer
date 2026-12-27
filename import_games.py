from chesscom import get_all_games
from database import initialize_database, save_games, count_games


if __name__ == "__main__":
    username = input("Enter your Chess.com username: ").strip()

    initialize_database()

    games = get_all_games(username)

    print(f"\nDownloaded {len(games)} games.")

    save_games(username, games)

    print(f"Games stored in database: {count_games(username)}")