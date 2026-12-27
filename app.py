from flask import Flask, render_template, request

from search import search_games
from game_stats import get_statistics

app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def index():
    results = None
    stats = None
    error = None

    username = ""
    fen = ""
    mode = "p"
    time_classes = ["bullet", "blitz", "rapid", "daily"]
    player_color = ""

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        fen = request.form.get("fen", "").strip()
        mode = request.form.get("mode", "p")
        time_classes = request.form.getlist("time_classes")
        player_color = request.form.get("player_color", "")

        try:
            if not username or not fen:
                raise ValueError("Please enter a username and FEN.")

            results = search_games(
                username,
                fen,
                exact=(mode == "e"),
                time_classes=time_classes,
                player_color=player_color or None
            )

            stats = get_statistics(results, username)

        except ValueError as exc:
            error = str(exc)

    return render_template(
        "index.html",
        results=results,
        stats=stats,
        error=error,
        username=username,
        fen=fen,
        mode=mode,
        time_classes=time_classes,
        player_color=player_color
    )


if __name__ == "__main__":
    app.run(debug=True)