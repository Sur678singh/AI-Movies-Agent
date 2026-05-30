from langchain_groq import ChatGroq
from dotenv import load_dotenv
from langgraph.graph import StateGraph,START,END
from typing import TypedDict,List
from langchain_tavily import TavilySearch
import pandas as pd
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import requests,re,os 

# **************************************** Load ENv And LLM *******************************
load_dotenv()
# llm
llm=ChatGroq(model='llama-3.1-8b-instant', temperature=0.2)

# *************************************** load Pickel file *******************************
movies=pd.read_csv('mymoviedb.csv')

# *************************************** FastAPI Server *********************************
app=FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# *********************************Serve Frontend UI****************************
app.mount("/public",StaticFiles(directory='public'),name='public')
# get request from server
@app.get("/")
def serve_frontend():
    return FileResponse("public/index.html")

# *************************************** STATE ******************************************
class MoviesState(TypedDict):
    user_movie:str
    recommendation:List[dict]
    web_info:str
    status:str
    response:str

# ************************************* Function for Graph *******************************
# first node function
def validate_movies(state: MoviesState):
    movie_name = state["user_movie"]
    movie_titles = movies["Title"].str.lower().values
    if movie_name.lower() not in movie_titles:
        return {
            "status": "Movie Not Found"
        }
    return {
        "status": "Movie Found"
    }

# helper function
def get_movie_details(movie_name):
    movie_data = movies[movies["Title"].str.lower() == movie_name.lower()]
    return movie_data.iloc[0]

# ========================= TMDB MOVIE DETAILS =========================

def get_movie_data(movie_name):
    api_key = os.getenv("OMDB_API_KEY")
    url = "https://www.omdbapi.com/"
    params = {
        "apikey": api_key,
        "t": movie_name
    }
    try:
        response = requests.get(url, params=params, timeout=10)
        data:dict = response.json()
        if data.get("Response") == "True":
            return {
                "title": data.get("Title", ""),
                "poster": data.get("Poster", ""),
                "year": data.get("Year", ""),
                "rating": data.get("imdbRating", ""),
                "genre": data.get("Genre", ""),
                "plot": data.get("Plot", "")
            }
    except Exception as e:
        print("OMDb Error:", e)
    return None

# second node:Web Search
def tavily_search(state: MoviesState):
    movie_name = state["user_movie"]
    query = f"""
    Best movies similar to {movie_name},
    trending movies,
    IMDb ratings,
    Netflix recommendations
    """
    tavily = TavilySearch(query=query,max_results=3)
    search_result:dict=tavily.invoke(query)
    web_data = ""

    # SAFELY HANDLE RESULTS
    results = search_result.get("results", [])
    for item in results:
        if isinstance(item, dict):
            content = item.get("content", "")
            web_data += content + "\n\n"

    return {
        "web_info": web_data
    }

# third Node
def recommend_movies(state:MoviesState):
    movie_name = state["user_movie"]
    if state.get("status") == "Movie Found":
        movie_info:dict = get_movie_details(movie_name)
        # Adjust column names according to your dataset
        genre = movie_info.get("Genre", "")
        Overview = movie_info.get("Overview", "")
        Original_Language = movie_info.get("Original_Language", "")

        prompt = f"""
        You are an expert AI Movie Recommendation System.

        User liked this movie:
        {movie_name}
        Genre:
        {genre}
        Overview:
        {Overview}
        Original_Language:
        {Original_Language}
        Web Search Information:
        {state["web_info"]}

        Recommend 5 similar Netflix movies.

        Recommendation Rules:
        - Recommend ONLY real movies
        - Match genre closely
        - Match mood and storytelling style
        - Match language if possible
        - Prefer popular and highly rated movies
        - Do NOT generate random movie names
        - Give ONLY movie names
        - Numbered list only
        """
    else:
        prompt = f"""
        You are an expert AI Movie Recommendation System.

        User searched:
        {movie_name}

        Web Search Information:
        {state["web_info"]}

        Your task is to recommend 5 REAL movies that are highly similar to the user's movie.
        Recommendation Rules:
        - Recommend ONLY real movies
        - Match genre closely
        - Match mood and storytelling style
        - Match language if possible
        - Prefer popular and highly rated movies
        - Do NOT generate random movie names
        - Give ONLY movie names
        - Numbered list only
        - Avoid recommendations based only on genre
        """
    response = llm.invoke(prompt).content
    # CLEAN MOVIE NAME
    movie_list = []
    for line in response.split("\n"):
        line = re.sub(r'^\d+\.\s*', '', line).strip()
        if line:
            movie_list.append(line)

    # GET TMDB DATA
    final_movies = []
    for movie in movie_list:
        details = get_movie_data(movie)
        if details:
            final_movies.append(details)

    return {'recommendation':final_movies}

# Fourth node 
def final_response(state:MoviesState):

    return {'response':state['recommendation']} 

# conditional code
def route_movie(state):
    if state["status"] == "Movie Found":
        return "movie_found"

    return "movie_not_found"

# ****************************************** Graph ************************************
graph=StateGraph(MoviesState)
# add node
graph.add_node('validate', validate_movies)
graph.add_node('tavily', tavily_search)
graph.add_node('recommend', recommend_movies)
graph.add_node('response', final_response)
# add edges
graph.add_edge(START,'validate')
graph.add_edge('validate','tavily')
graph.add_conditional_edges(
    "tavily",
    route_movie,
    {
        "movie_found": "recommend",
        "movie_not_found": "recommend"
    }
)
graph.add_edge('recommend','response')
graph.add_edge('response',END)

agent=graph.compile()

# ******************************************* Connect FastAPI ********************************
class MoviesReq(BaseModel):
    query:str

@app.post("/recommend")
def recommend_movie(req:MoviesReq):
    result = agent.invoke({"user_movie": req.query})
    return {
        'status': result.get('status', ""),
        "recommendation": result.get('recommendation', [])
    }
