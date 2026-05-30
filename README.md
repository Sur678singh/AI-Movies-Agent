# 🎬 AI-Powered Movie Recommendation Agent

An intelligent movie recommendation system built using LangGraph, FastAPI, Groq LLM, Tavily Search, and OMDb API.
The system analyzes a user's favorite movie and generates highly relevant recommendations based on movie metadata, web search insights, genre, storyline, mood, and audience appeal.

---

# 🚀 Features

- AI-powered movie recommendations
- LangGraph workflow orchestration
- FastAPI backend API
- Tavily web search integration
- OMDb API integration for movie posters and metadata
- Real-time movie recommendations
- Responsive web interface
- Movie posters, ratings, genres, and plot summaries
- Supports movies not present in the local dataset

---

# 🧠 Tech Stack

## AI / LLM
- LangGraph
- LangChain
- Groq LLM (Llama 3.3 70B)

## Backend
- FastAPI
- Python

## OMTB and Tavily
- Tavily Search API
- OMDB API

## Frontend
- HTML
- CSS
- JavaScript

---

# 📂 Project Structure

```bash
MediAssist-AI/
│
├── mymoviesdb.csv
├── AIMedicalAgent.py
├── .env
├── requirements.txt
│
├── public/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
└── README.md
```

---

# ⚙️ Installation

## 1️⃣ Clone Repository

```bash
git clone https://github.com/yourusername/ai-movie-agent.git
cd ai-movie-agent
```

---

## 2️⃣ Create Virtual Environment

```bash
python -m venv venv
```

### Activate Environment

#### Windows

```bash
venv\Scripts\activate
```

---

## 3️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

---

# 🔑 Environment Variables

Create a `.env` file:

```env
GROQ_API_KEY=your_groq_api_key
TAVILY_API_KEY=your_groq_api_key
OMDB_API_KEY=your_groq_api_key
```

---

# ▶️ Run Backend

```bash
uvicorn app:app --reload
```

Backend runs on:

```bash
http://127.0.0.1:8000
```

---

# 🌐 Run Frontend

Simply open:

```bash
index.html
```

or use Live Server in VS Code.

---
# 🧠 LangGraph Workflow

```FLOW
START │ ▼ Validate Movie │ ▼ Tavily Search │ ▼ Movie Found? │ ┌─┴─┐ │ │ YES NO │ │ └─┬─┘ ▼ AI Recommendation ▼ OMDb Metadata ▼ Response ▼ END
```

---
# 📡 API Endpoint

## POST `/recommend`

# 💡 Example Queries

## Query

```
{ 
    "query": "KGF Chapter 1" 
}
```

## Response
```
{ 
    "status": "Movie Found",
     "recommendation":
        [{ 
            "title": "Baahubali 2: The Conclusion",
            "poster": "poster_url",
            "year": "2017",
            "rating": "8.2",
            "genre": "Action, Drama",
            "plot": "Movie description..." 
            }] 
}
```


# 🔮 Future Improvements

- TMDB Integration
- Movie Trailers
- Watchlist Feature
- User Authentication
- Personalized Recommendations
- Recommendation History
- Vector Database Search
- Semantic Similarity Search
- Multi-Agent Recommendation System


# 👨‍💻 Author

**Suryansh Singh**

AI & Data Science Enthusiast  
Passionate about building intelligent AI systems using LLMs, LangGraph, and Deep Learning.

---

# ⭐ If you like this project

Give this repository a ⭐ on GitHub!