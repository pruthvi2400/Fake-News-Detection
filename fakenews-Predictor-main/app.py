from flask import Flask, render_template, request

from fakenews import clean, load_models, predict

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 512_000


@app.errorhandler(413)
def too_large(error):
    return render_template("index.html", error="Please submit a shorter article."), 413


@app.route("/", methods=["GET", "POST"])
def index():
    news = request.form.get("news", "")
    votes = error = summary = None
    if request.method == "POST":
        if len(news) > 30000:
            error = "Please limit the article to 30,000 characters."
            news = news[:30000]
        elif len((body := clean(news)).split()) < 10:
            error = "Enter at least 10 English words from the article."
        else:
            votes = predict(body)
            if not votes:
                error = "No familiar terms found. Try a longer English excerpt."
            else:
                real = sum(votes.values())
                summary = ("Even split" if real == 2 else
                           "Leans real" if real > 2 else "Leans fake")
    return render_template("index.html", news=news, votes=votes, error=error,
                           summary=summary), 400 if error else 200


if __name__ == "__main__":
    load_models()
    app.run()
