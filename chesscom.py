import requests

BASE_URL = "https://api.chess.com/pub"

HEADERS = {
    "User-Agent": "PawnStructureExplorer/0.1"
}


def get_archives(username):
    url = f"{BASE_URL}/player/{username}/games/archives"

    response = requests.get(url, headers=HEADERS, timeout=30)
    response.raise_for_status()

    return response.json()["archives"]


def get_monthly_games(archive_url):
    response = requests.get(
        archive_url, headers=HEADERS, timeout=30
    )
    response.raise_for_status()

    return response.json()["games"]


def get_all_games(username, time_classes=None):
    archives = get_archives(username)
    all_games = []

    for i, archive in enumerate(archives):
        print(f"Downloading archive {i + 1}/{len(archives)}")

        games = get_monthly_games(archive)

        for game in games:

            # Exclude non-standard chess variants
            if game["rules"] != "chess":
                continue

            # Filter by selected time controls
            if time_classes is not None:
                if game["time_class"] not in time_classes:
                    continue

            all_games.append(game)

    return all_games


if __name__ == "__main__":
    username = input("Enter your Chess.com username: ").strip()

    games = get_all_games(username)

    print(f"\nTotal standard chess games: {len(games)}")

    for time_class in ["bullet", "blitz", "rapid", "daily"]:
        count = sum(
            game["time_class"] == time_class for game in games
        )

        print(f"{time_class.capitalize()}: {count}")