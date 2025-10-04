from typing import TypedDict
from pydantic import BaseModel
import uvicorn
from fastapi import FastAPI
from langgraph.graph import StateGraph
from langchain_groq import ChatGroq
from langchain.prompts import ChatPromptTemplate
from langchain_community.tools.tavily_search import TavilySearchResults
from dotenv import load_dotenv

load_dotenv()

# ------------------------------
# Define State Schema
# ------------------------------
class State(TypedDict):
    To: str
    From: str
    days: int
    plan_type: str
    hotels: str
    final_plan: str

# ------------------------------
# Node 1: Collect Input
# ------------------------------
def take_input(state: State) -> State:
    return {
        "To": state["To"],
        "From": state["From"],
        "days": state["days"],
        "plan_type": state["plan_type"]
    }

# ------------------------------
# Node 2: Tavily Hotels Search
# ------------------------------
def hotel_recommendations(state: State) -> State:
    tavily = TavilySearchResults(max_results=5)
    query = f"Best hotels in {state['To']} for tourists according to {state['plan_type']} budget. Add proper details of hotels as well."
    results = tavily.invoke(query)

    hotels = "\n".join(
        [f"- {r['title']}: {r['url']}" for r in results]
    )

    return {
        "To": state["To"],
        "From": state["From"],
        "days": state["days"],
        "plan_type": state["plan_type"],
        "hotels": hotels
    }

# ------------------------------
# Node 3: LLM Integration
# ------------------------------
def llm_integration(state: State) -> State:
    llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0.3)

    prompt = ChatPromptTemplate.from_template(
        """You are a professional tour guide. 
        Create a detailed {days}-day travel itinerary from {From} to {To}.
        
        Use the following hotel recommendations as part of the plan:
        {hotels}
        
        Plan type: {plan_type} (budget can be low, middle, or high).
        Adjust hotel and activity recommendations accordingly.
        
        Requirements:
        - Structure the itinerary by day.
        - Recommend hotels for each night stay (from provided list).
        - Include sightseeing, culture, and food suggestions.
        - If you create tables, include a column for "Why it is a must".
        - Provide separate tables for each day if possible.
        - Add precautions and important key points to remember.
        - Do NOT mention external sources or references.
        - Do NOT include text like "all hotels are provided from the list".
        """
    )

    formatted_prompt = prompt.format_messages(
        From=state["From"],
        To=state["To"],
        days=state["days"],
        hotels=state["hotels"],
        plan_type=state["plan_type"]
    )
    response = llm.invoke(formatted_prompt)

    return {"final_plan": response.content}

# ------------------------------
# Build LangGraph
# ------------------------------
graph = StateGraph(State)

graph.add_node("InputCollector", take_input)
graph.add_node("HotelFinder", hotel_recommendations)
graph.add_node("LLMIntegration", llm_integration)

# Flow: input → hotels → llm
graph.set_entry_point("InputCollector")
graph.add_edge("InputCollector", "HotelFinder")
graph.add_edge("HotelFinder", "LLMIntegration")

graph_app = graph.compile()

# ------------------------------
# FastAPI App
# ------------------------------
app = FastAPI()

class GenerateRequest(BaseModel):
    To: str
    From: str
    days: int
    plan_type: str

@app.post("/plan")
def planning(plan: GenerateRequest):
    request = {
        "From": plan.From,
        "To": plan.To,
        "days": plan.days,
        "plan_type": plan.plan_type
    }
    results = graph_app.invoke(request)
    return {"plan": results["final_plan"]}

if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
