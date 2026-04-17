// 🔥 GLOBAL STATE
let page = 1;
let loading = false;
let currentMovie = "";

// 🚀 START APP
window.onload = function () {
    loadMovies();
};

// 🔥 LOADER
function showOverlay() {
    document.getElementById("overlay-loader").style.display = "flex";
}

function hideOverlay() {
    document.getElementById("overlay-loader").style.display = "none";
}

// 🎬 LOAD MOVIES (PAGINATION)
function loadMovies() {
    if (loading) return;
    loading = true;

    showOverlay();

    fetch(`http://127.0.0.1:5000/movies/${page}`)
        .then(res => res.json())
        .then(data => {
            appendMovies(data);
            page++;
        })
        .catch(err => console.error("Load error:", err))
        .finally(() => {
            loading = false;
            hideOverlay();
        });
}

// 🎬 APPEND MOVIES
function appendMovies(data, containerId = "movies") {
    let container = document.getElementById(containerId);

    data.forEach(movie => {
        let div = document.createElement("div");
        div.classList.add("movie", "fade-in");

        div.innerHTML = `
            <img src="${movie.poster}" loading="lazy">
            <div class="movie-content">
                <h4>${movie.title}</h4>
                <button onclick="event.stopPropagation(); getRecommendations(${movie.id})">
                    Recommend
                </button>
            </div>
        `;

        div.onclick = () => showDetails(movie.title);

        container.appendChild(div);
    });
}

// ♾ INFINITE SCROLL
window.onscroll = function () {
    if (window.innerHeight + window.scrollY >= document.body.offsetHeight - 100) {
        loadMovies();
    }
};

// 🎯 RECOMMENDATIONS
function getRecommendations(id) {
    showOverlay();

    fetch(`http://127.0.0.1:5000/recommend/${id}`)
        .then(res => res.json())
        .then(data => {
            displayMovies(data, "recommendations");
        })
        .catch(err => console.error("Recommendation error:", err))
        .finally(hideOverlay);
}

// 🔍 SMART SEARCH (🔥 IMPROVED UX)
function searchMovie() {
    let name = document.getElementById("searchInput").value.toLowerCase();

    if (!name) return;

    showOverlay();

    let messageBox = document.getElementById("searchMessage");
    let movieContainer = document.getElementById("movies");

    // clear old UI
    messageBox.innerHTML = "";
    movieContainer.innerHTML = "";

    fetch(`http://127.0.0.1:5000/search/${name}`)
        .then(res => res.json())
        .then(data => {

            let found = data.some(movie =>
                movie.title.toLowerCase().includes(name)
            );

            // ❌ NOT FOUND (NEW UI)
            if (!found) {

                messageBox.innerHTML = `
                    <div class="not-found-center">
                        <h2>❌ Movie Not Found</h2>
                        <p>Try another search or check suggestions below 👇</p>
                    </div>

                    <h3 class="suggest-title">🎬 You may like:</h3>
                `;

                fetch(`http://127.0.0.1:5000/movies/1`)
                    .then(res => res.json())
                    .then(defaultMovies => {
                        appendMovies(defaultMovies); // goes into #movies
                    });

                return;
            }

            // ✅ NORMAL SEARCH
            appendMovies(data);
        })
        .catch(err => console.error(err))
        .finally(hideOverlay);
}

// 🎬 DISPLAY MOVIES
function displayMovies(data, containerId) {
    let container = document.getElementById(containerId);
    container.innerHTML = "";

    appendMovies(data, containerId);
}

// 🎬 SHOW DETAILS
function showDetails(title) {
    currentMovie = title;

    showOverlay();

    fetch(`http://127.0.0.1:5000/movie/${encodeURIComponent(title)}`)
        .then(res => res.json())
        .then(data => {
            document.getElementById("modalPoster").src = data.poster || "";
            document.getElementById("modalTitle").innerText = data.title || "No Title";
            document.getElementById("modalGenre").innerText = "Genre: " + (data.genre || "N/A");
            document.getElementById("modalPlot").innerText = data.plot || "";
            document.getElementById("modalRating").innerText = "⭐ " + (data.rating || "N/A");

            let modal = document.getElementById("movieModal");
            modal.style.display = "block";
            modal.classList.add("show");

            document.getElementById("trailerContainer").innerHTML = "";
        })
        .catch(err => console.error("Details error:", err))
        .finally(hideOverlay);
}

// ▶ PLAY TRAILER
function playTrailer() {
    let container = document.getElementById("trailerContainer");

    let query = encodeURIComponent(currentMovie + " trailer");

    container.innerHTML = `
        <iframe 
            width="100%" 
            height="300"
            src="https://www.youtube.com/embed?listType=search&list=${query}"
            frameborder="0"
            allowfullscreen>
        </iframe>
    `;
}

// ❌ CLOSE MODAL
function closeModal() {
    let modal = document.getElementById("movieModal");

    modal.classList.remove("show");

    setTimeout(() => {
        modal.style.display = "none";
    }, 300);

    document.getElementById("trailerContainer").innerHTML = "";
}