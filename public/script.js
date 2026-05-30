// Configuration
const API_URL = 'https://ai-movies-agent.onrender.com'; 

// DOM Elements
const movieInput = document.getElementById('movieInput');
const searchBtn = document.getElementById('searchBtn');
const resetBtn = document.getElementById('resetBtn');
const loading = document.getElementById('loading');
const results = document.getElementById('results');
const error = document.getElementById('error');
const recommendationsList = document.getElementById('recommendationsList');
const movieSearched = document.getElementById('movieSearched');
const statusMessage = document.getElementById('statusMessage');
const webInfoSection = document.getElementById('webInfo');

// Event Listeners
searchBtn.addEventListener('click', handleSearch);
resetBtn.addEventListener('click', resetSearch);
movieInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        handleSearch();
    }
});

/**
 * Handle movie search
 */
async function handleSearch() {
    const query = movieInput.value.trim();

    if (!query) {
        showError('Please enter a movie name');
        return;
    }

    // Hide error and results
    error.classList.add('hidden');
    results.classList.add('hidden');

    // Show loading state
    loading.classList.remove('hidden');

    try {
        const response = await fetch(`${API_URL}/recommend`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ query }),
        });

        if (!response.ok) {
            throw new Error(`Server error: ${response.status}`);
        }

        const data = await response.json();
        console.log("Recommendations:", data.recommendation);
        displayResults(data, query);

    } catch (err) {
        console.error('Error:', err);
        showError(
            `Unable to connect to the recommendation server. Make sure your FastAPI server is running at ${API_URL}`
        );
    } finally {
        loading.classList.add('hidden');
    }
}

/**
 * Display results
 */
function displayResults(data, query) {
    // Set searched movie
    movieSearched.textContent = `You searched for: "${query}"`;

    // Display status message
    displayStatusMessage(data.status);

    // Parse and display recommendations
    displayRecommendations(data.recommendation);

    // Display web info if available
    if (data.web_info) {
        displayWebInfo(data.web_info);
    }

    // Show results section
    results.classList.remove('hidden');
    results.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

/**
 * Display status message
 */
function displayStatusMessage(status) {
    if (status === 'Movie Found') {
        statusMessage.textContent = '✅ Movie found in database! Generating AI recommendations...';
        statusMessage.classList.add('found');
        statusMessage.classList.remove('not-found');
    } else {
        statusMessage.textContent =
            '⚠️ Movie not in database. Generating recommendations based on web search...';
        statusMessage.classList.add('not-found');
        statusMessage.classList.remove('found');
    }
}

/**
 * Parse and display recommendations
 */
function displayRecommendations(recommendations) {

    // recommendationsList already top me define hai
    recommendationsList.innerHTML = "";

    // No recommendations
    if (!recommendations || recommendations.length === 0) {

        recommendationsList.innerHTML = `
            <div class="no-results">
                No recommendations found.
            </div>
        `;

        return;
    }

    recommendations.forEach((movie) => {

        recommendationsList.innerHTML += `
            <div class="movie-card">

                <img
                    src="${
                        movie.poster && movie.poster !== "N/A"
                            ? movie.poster
                            : "https://via.placeholder.com/300x450?text=No+Poster"
                    }"
                    alt="${movie.title}"
                    class="movie-poster"
                >

                <div class="movie-info">

                    <h3>${movie.title}</h3>

                    <p><strong>⭐ Rating:</strong> ${movie.rating}</p>

                    <p><strong>📅 Year:</strong> ${movie.year}</p>

                    <p><strong>🎭 Genre:</strong> ${movie.genre}</p>

                    <p><strong>📝 Plot:</strong> ${movie.plot}</p>

                </div>

            </div>
        `;
    });
}

/**
 * Create a recommendation card
 */
function createRecommendationCard(movieName, number) {
    const card = document.createElement('div');
    card.className = 'recommendation-card';

    card.innerHTML = `
        <div class="recommendation-number">${number}</div>
        <h3 class="recommendation-title">${escapeHtml(movieName)}</h3>
    `;

    return card;
}

/**
 * Display web search information
 */
function displayWebInfo(webInfo) {
    if (!webInfo || webInfo.trim() === '') {
        webInfoSection.innerHTML = '';
        return;
    }

    webInfoSection.innerHTML = `
        <h3>📰 Web Search Insights</h3>
        <div class="web-info-content">${escapeHtml(webInfo)}</div>
    `;
}

/**
 * Reset search
 */
function resetSearch() {
    movieInput.value = '';
    movieInput.focus();
    results.classList.add('hidden');
    error.classList.add('hidden');
    recommendationsList.innerHTML = '';
    webInfoSection.innerHTML = '';
}

/**
 * Show error message
 */
function showError(message) {
    error.textContent = message;
    error.classList.remove('hidden');
    results.classList.add('hidden');
    error.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

/**
 * Escape HTML special characters
 */
function escapeHtml(text) {
    const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;',
    };
    return text.replace(/[&<>"']/g, (m) => map[m]);
}

// Optional: Set focus on load
movieInput.focus();