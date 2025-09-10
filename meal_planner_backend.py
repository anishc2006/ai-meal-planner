import os 
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph,END
from dotenv import load_dotenv
from typing import TypedDict,Optional

load_dotenv()
groq_api_key = os.getenv("GROQ_API_KEY")

llm = ChatGroq(
    api_key=groq_api_key,
    model="llama-3.3-70b-versatile",      
    temperature=1.5
)
class MealPlannerState(TypedDict, total=False):
    calories: Optional[int]
    macros: Optional[str]
    restrictions: Optional[str]
    cuisine: Optional[str]
    meals_per_day: Optional[int]
    budget: Optional[str]
    assistant_message: Optional[str]

def greeting(state: MealPlannerState) -> dict:
    return {**state,"assistant_message": "👋 Hey there! I'm your meal planner assistant. Let's build a weekly plan for you. Can I start by asking your daily calorie target?"}
def collecting_preferences(state: MealPlannerState) -> dict:
    missing = []
    if not state.get("calories"): missing.append("calories target")
    if not state.get("macros"): missing.append("macros (protein/carbs/fats)")
    if not state.get("restrictions"): missing.append("dietary restrictions")
    if not state.get("cuisine"): missing.append("preferred cuisine(s)")
    if not state.get("meals_per_day"): missing.append("number of meals per day")
    if not state.get("budget"): missing.append("budget")

    if missing:
        question = f"Can you please tell me your {missing[0]}?"
        return {"assistant_message": question}  
    else:
        return {"assistant_message": "Perfect! I have all the necessary details. Shall I generate your weekly meal plan?"}

def generate_meal_plan(state:MealPlannerState)->dict:
    prompt=f"""
    You are a certified nutritionist. Generate a 7-day Structured meal plan.
    Prefrences:
    - Calories/day: {state.get("calories")}
    - Macros: {state.get("macros")}
    - Restrictions: {state.get("restrictions")}
    - Cuisine: {state.get("cuisine")}
    - Meals/day: {state.get("meals_per_day")}
    - Budget: {state.get("budget")} 
   
    ### Format your response EXACTLY like this (for parsing):

    MONDAY(DAY 1):
    - Breakfast: ...
    - Lunch: ...
    - Dinner: ...
    - Total Calories: ...

    TUESDAY(DAY 2):
    - Breakfast: ...
    ...

    SUNDAY(DAY 7):
    - Breakfast: ...
    - Lunch: ...
    - Dinner: ...
    - Total Calories: ...

    ### Shopping List (grouped by category):
    - Vegetables: ...
    - Proteins: ...
    - Grains: ...
    - Others: ... 
    """
    resp = llm.invoke(prompt)
    return {"assistant_message": resp.content}

graph=StateGraph(MealPlannerState)
graph.add_node("greet", greeting)
graph.add_node("collect", collecting_preferences)
graph.add_node("generate", generate_meal_plan)
graph.set_entry_point("greet")
graph.add_edge("greet", "collect")
graph.add_edge("collect", "generate")
graph.add_edge("generate", END)

meal_planner_graph=graph.compile()

