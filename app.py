from flask import Flask, render_template_string, request, redirect, url_for, session
import random
from hangman_words import word_list
from hangman_art import stages, logo

app = Flask(__name__)
app.secret_key = "change-this-secret-key"  # needed for session storage

MAX_LIVES = 6

def new_game():
    """Start a new game state."""
    word = random.choice(word_list)
    return {
        "chosen_word": word,
        "display": "_" * len(word),
        "lives": MAX_LIVES,
        "guessed": []
    }

TEMPLATE = """
<!doctype html>
<html>
  <head>
    <title>Hangman</title>
    <style>
      body { font-family: monospace; background:#111; color:#eee; text-align:center; }
      input { font-size: 1.2rem; padding: 0.3rem; }
      button { font-size: 1.2rem; padding: 0.3rem 0.8rem; }
      .word { font-size: 2rem; letter-spacing: 0.3rem; }
      .msg { margin: 1rem; }
      pre { text-align:left; display:inline-block; }
      a { color: #4ecdc4; }
    </style>
  </head>
  <body>
    <pre>{{ logo }}</pre>
    <h2 class="word">{{ display }}</h2>
    <p>Lives left: {{ lives }} / {{ max_lives }}</p>
    <pre>{{ stage }}</pre>
    <p>Guessed letters: {{ guessed|join(", ") if guessed else "None yet" }}</p>

    {% if message %}
      <div class="msg">{{ message }}</div>
    {% endif %}

    {% if won %}
      <h3>You WIN! 🎉</h3>
      <p>The word was: {{ chosen_word }}</p>
      <p><a href="{{ url_for('reset') }}">Play again</a></p>
    {% elif lost %}
      <h3>You LOSE 💀</h3>
      <p>The word was: {{ chosen_word }}</p>
      <p><a href="{{ url_for('reset') }}">Try again</a></p>
    {% else %}
      <form method="post">
        <input name="guess" maxlength="1" required autofocus autocomplete="off">
        <button type="submit">Guess</button>
      </form>
      <p><a href="{{ url_for('reset') }}">Reset game</a></p>
    {% endif %}
  </body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def index():
    if "game" not in session:
        session["game"] = new_game()

    game = session["game"]
    message = ""

    if request.method == "POST":
        guess = request.form["guess"].lower()

        if not guess.isalpha() or len(guess) != 1:
            message = "Please enter a single letter."
        elif guess in game["guessed"]:
            message = f"You already guessed '{guess}'."
        else:
            game["guessed"].append(guess)
            word = game["chosen_word"]
            display_list = list(game["display"])

            if guess in word:
                for i, letter in enumerate(word):
                    if letter == guess:
                        display_list[i] = guess
                game["display"] = "".join(display_list)
                message = f"Good guess: {guess}"
            else:
                game["lives"] -= 1
                message = f"You guessed {guess}, that's not in the word. You lose a life."

        session["game"] = game
        return redirect(url_for("index"))

    # Game status
    won = "_" not in game["display"]
    lost = game["lives"] <= 0

    # stages list is ordered so that index == lives remaining
    stage_index = game["lives"]
    if stage_index < 0:
        stage_index = 0
    if stage_index >= len(stages):
        stage_index = len(stages) - 1

    return render_template_string(
        TEMPLATE,
        logo=logo,
        display=game["display"],
        lives=game["lives"],
        max_lives=MAX_LIVES,
        stage=stages[stage_index],
        guessed=game["guessed"],
        won=won,
        lost=lost,
        chosen_word=game["chosen_word"],
        message=message
    )

@app.route("/reset")
def reset():
    session["game"] = new_game()
    return redirect(url_for("index"))

if __name__ == "__main__":
    # Local dev
    app.run(debug=True)