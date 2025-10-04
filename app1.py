from typing import TypedDict
from pydantic import BaseModel
import uvicorn
from fastapi import FastAPI
from langgraph.graph import StateGraph
from langchain_groq import ChatGroq
from langchain.prompts import ChatPromptTemplate
from dotenv import load_dotenv

load_dotenv()

# ------------------------------
# Define State Schema
# ------------------------------
class State(TypedDict):
    To:str
    From: str
    days: int
    plan_type: str
    final_plan: str

# ------------------------------
# Node 1: Collect Input
# ------------------------------
def take_input(state: State) -> State:
    return {
        "To":state["To"],
        "From": state["From"],
        "days": state["days"],
        "plan_type": state["plan_type"]
    }

# ------------------------------
# Node 2: LLM Integration (direct, no Tavily)
# ------------------------------
def llm_integration(state: State) -> State:
    llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0.3)

    prompt = ChatPromptTemplate.from_template(
        """You are a professional tour guide. 
        Create a detailed {days}-day travel itinerary from {From} to {To}.

        This is the plan type: {plan_type} (budget can be low, middle, or high).
        Adjust your hotel and activity recommendations accordingly.

        Requirements:
        - Structure the itinerary by day.
        - Recommend hotels for each night stay (you decide, no external tool).
        - Include sightseeing, culture, and food suggestions.
        - If you create tables, include a column for "Why it is a must".
        - Provide separate tables for each day if possible.
        - Add precautions and important key points to remember.
        - Do NOT mention external sources or references.
        """
    )

    formatted_prompt = prompt.format_messages(
        From=state["From"],
        To=state["To"],
        days=state["days"],
        plan_type=state["plan_type"]
    )

    response = llm.invoke(formatted_prompt)
    return {"final_plan": response.content}

# ------------------------------
# Build LangGraph
# ------------------------------
graph = StateGraph(State)

graph.add_node("InputCollector", take_input)
graph.add_node("LLMIntegration", llm_integration)

# Flow: input → llm
graph.set_entry_point("InputCollector")
graph.add_edge("InputCollector", "LLMIntegration")

graph_app = graph.compile()

# ------------------------------
# FastAPI App
# ------------------------------
app = FastAPI()

class GenerateRequest(BaseModel):
    To: str
    From:str
    days: int
    plan_type: str

@app.post("/plan")
def planning(plan: GenerateRequest):
    request = {
        "From":plan.From,
        "To": plan.To,
        "days": plan.days,
        "plan_type": plan.plan_type
        
    }
    results = graph_app.invoke(request)
    return {"plan": results["final_plan"]}

if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
