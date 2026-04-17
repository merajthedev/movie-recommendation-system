from urllib.parse import unquote 
from flask import Flask, jsonify
from flask_cors import CORS
import pandas as pd
import requests
import json
import os

from sklearn.metrics.pairwise import cosine_similarity
from sklearn.feature_extraction.text import TfidfVectorizer

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})

# 🔑 OMDb API KEY
API_KEY = "2dd8e9b2"

# 📁 Cache file
CACHE_FILE = "poster_cache.json"

# Load dataset
movies = pd.read_csv("movies.csv")
movies['genre'] = movies['genre'].fillna("")

# 🧠 Hybrid AI (title + genre)
movies["content"] = movies["title"] + " " + movies["genre"]

tfidf = TfidfVectorizer(stop_words='english')
tfidf_matrix = tfidf.fit_transform(movies["content"])

similarity = cosine_similarity(tfidf_matrix)

# ⚡ Load poster cache
if os.path.exists(CACHE_FILE):
    with open(CACHE_FILE, "r") as f:
        poster_cache = json.load(f)
else:
    poster_cache = {}

def save_cache():
    with open(CACHE_FILE, "w") as f:
        json.dump(poster_cache, f)

# 🎥 Poster function (cached)
def get_poster(title):
    if title in poster_cache:
        return poster_cache[title]

    try:
        url = f"http://www.omdbapi.com/?apikey={API_KEY}&t={title}"
        res = requests.get(url, timeout=3).json()

        if res.get("Poster") and res["Poster"] != "N/A":
            poster_cache[title] = res["Poster"]

            # save occasionally to avoid reload loop
            if len(poster_cache) % 10 == 0:
                save_cache()

            return res["Poster"]

    except:
        pass

    return "https://dummyimage.com/300x450/000/fff&text=No+Image"

# 🧑 user behavior (basic)
user_history = []

# 🏠 Home
@app.route("/")
def home():
    return "🚀 Ultimate AI Movie Recommender Running"

# ♾ Pagination (infinite scroll)
@app.route("/movies/<int:page>")
def get_movies(page):
    per_page = 10
    start = (page - 1) * per_page
    end = start + per_page

    subset = movies.iloc[start:end]

    data = []
    for _, row in subset.iterrows():
        movie = row.to_dict()
        movie["poster"] = get_poster(movie["title"])
        data.append(movie)

    return jsonify(data)

# 🎯 Hybrid Recommendation
@app.route("/recommend/<int:movie_id>")
def recommend(movie_id):
    movie_index = movies[movies['id'] == movie_id].index

    if len(movie_index) == 0:
        return jsonify([])

    movie_index = movie_index[0]

    # track user
    user_history.append(movie_id)

    distances = list(enumerate(similarity[movie_index]))
    distances = sorted(distances, key=lambda x: x[1], reverse=True)

    recommended = []

    for i in distances[1:]:
        movie = movies.iloc[i[0]].to_dict()
        movie["poster"] = get_poster(movie["title"])
        recommended.append(movie)

        if len(recommended) == 5:
            break

    return jsonify(recommended)

# 🔍 Smart NLP Search
@app.route("/search/<string:query>")
def smart_search(query):
    try:
        query_vec = tfidf.transform([query])
        scores = cosine_similarity(query_vec, tfidf_matrix).flatten()

        top_indices = scores.argsort()[::-1][:10]

        results = []
        for i in top_indices:
            movie = movies.iloc[i].to_dict()
            movie["poster"] = get_poster(movie["title"])
            results.append(movie)

        return jsonify(results)

    except Exception as e:
        return jsonify({"error": str(e)})

# 🎬 Movie Details

@app.route("/movie/<string:title>")
def movie_details(title):
    try:
        title = unquote(title)  # 🔥 VERY IMPORTANT

        url = f"http://www.omdbapi.com/?apikey={API_KEY}&t={title}"
        res = requests.get(url, timeout=5).json()

        data = {
            "title": res.get("Title"),
            "genre": res.get("Genre"),
            "plot": res.get("Plot"),
            "rating": res.get("imdbRating"),
            "poster": res.get("Poster")
        }

        return jsonify(data)

    except Exception as e:
        return jsonify({"error": str(e)})

# ▶ Trailer (YouTube search link)
@app.route("/trailer/<string:title>")
def get_trailer(title):
    try:
        query = title + " trailer"
        youtube_url = f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}"
        return jsonify({"url": youtube_url})

    except Exception as e:
        return jsonify({"error": str(e)})

# 🚀 Run server (NO AUTO REFRESH)
if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)