import pandas as pd
import ast

# Load dataset
df = pd.read_csv("tmdb_5000_movies.csv")

# Keep only needed columns
df = df[['id', 'title', 'genres']]

# Function to extract genre names
def extract_genres(text):
    try:
        genres = ast.literal_eval(text)
        return " ".join([g['name'] for g in genres])
    except:
        return ""

# Apply function
df['genre'] = df['genres'].apply(extract_genres)

# Final dataset
df = df[['id', 'title', 'genre']]

# Save clean dataset
df.to_csv("movies.csv", index=False)

print("✅ movies.csv created successfully")