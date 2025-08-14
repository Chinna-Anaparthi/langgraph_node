import os
from typing import TypedDict
from langgraph.graph import StateGraph, START, END
import google.generativeai as genai
from dotenv import load_dotenv

#env variables
load_dotenv()

# 1. API key setup
api_key = os.getenv("GOOGLE_API_KEY")
print("API Key:", api_key)  # Debugging line to check if the key is loaded
if not api_key:
    raise ValueError("Google API key not found. Please set the GOOGLE_API_KEY environment variable.")

genai.configure(api_key=api_key)

# 2. State definition
class StateData(TypedDict):
    graph_state: str
    user_input: str
    gemini_response: str

# 3. Node functions
def node_1(state: StateData):
    print("Node 1 executed")
    state["graph_state"] = "Node 1"
    return state

def node_2(state: StateData):
    prompt = state.get("user_input", "")
    model = genai.GenerativeModel("gemini-1.5-flash")
    response = model.generate_content(prompt)
    state["gemini_response"] = response.text
    state["graph_state"] = "gemini_called"
    print("Gemini responded:", state["gemini_response"])
    return state

# 4. Build the graph
builder = StateGraph(StateData)
builder.add_node("node_1", node_1)
builder.add_node("node_2", node_2)
builder.add_edge(START, "node_1")
builder.add_edge("node_1", "node_2")
builder.add_edge("node_2", END)

graph = builder.compile()

# 5. Run the graph
initial_state: StateData = {
    "graph_state": "Initial State",
    "user_input": "what is python?",
    "gemini_response": "",
}
result = graph.invoke(initial_state)
print("Final state:", result)
