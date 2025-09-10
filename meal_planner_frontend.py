import streamlit as st
from meal_planner_backend import meal_planner_graph

st.set_page_config(page_title="Weekly Meal Planner", page_icon="🥗", layout="wide")

st.markdown(
    """
    <style>
        .stApp { background-color: #0e1117; color: #ffffff; }
        section[data-testid="stSidebar"] { background-color: #1a1d23; }
        div.stButton > button {
            background-color: #4CAF50; color: white; border-radius: 10px;
            padding: 0.5em 1em; font-weight: bold; border: none;
        }
        div.stButton > button:hover { background-color: #45a049; color: #fff; }
        .stTextInput > div > div > input { background-color: #262730; color: white; }
        .stChatMessage { background-color: #1a1d23; border-radius: 10px; padding: 10px; }
    </style>
    """,
    unsafe_allow_html=True
)

st.markdown("<h1 style='text-align: center;'>🥗 Weekly Meal Planner</h1>", unsafe_allow_html=True)

if "messages" not in st.session_state:
    st.session_state.messages = []
if "state" not in st.session_state:
    st.session_state.state = {
        "calories": None,
        "macros": None,
        "restrictions": None,
        "cuisine": None,
        "meals_per_day": None,
        "budget": None
    }
if "meal_plan" not in st.session_state:
    st.session_state.meal_plan = None
if "current_key" not in st.session_state:
    st.session_state.current_key = None

def reset_app():
    st.session_state.messages = []
    st.session_state.state = {
        "calories": None,
        "macros": None,
        "restrictions": None,
        "cuisine": None,
        "meals_per_day": None,
        "budget": None,
    }
    st.session_state.meal_plan = None
    st.session_state.current_key = None
    st.rerun()

questions = [
    ("calories", "So, What will be your daily calorie intake? "
    "(Don't know your calories? Just enter your age, weight, height, gender, and goal (lose, maintain, or gain) and I'll compute it for you.)"),
    ("macros", "Please enter your macros in grams(protein/carbs/fats) in this format (40/40/20) :"),
    ("restrictions", "Any dietary restrictions?"),
    ("cuisine", "Which cuisine do you prefer?"),
    ("meals_per_day", "How many meals do you want to plan per day ?"),
    ("budget", "What is your budget (low/medium/high)?")
]

def next_question():
    for key, q in questions:
        if not st.session_state.state[key]:
            return key, q
    return None, None

if not st.session_state.messages:
    st.session_state.messages.append(
        {"role": "assistant", "content": "👋 HOLA !! I'm your personal WEEKLY MEAL PLANNING ASSISTANT . Let's start ?"}
    )

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("Reply here..."):
    prompt = prompt.strip()
    st.session_state.messages.append({"role": "user", "content": prompt})

    if st.session_state.current_key:
        st.session_state.state[st.session_state.current_key] = prompt

    next_key, next_q = next_question()
    if next_q:
        st.session_state.current_key = next_key
        st.session_state.messages.append({"role": "assistant", "content": next_q})
    else:
        st.session_state.current_key = None
        summary = f"""
        ✅ Perfect! I have all your details:

        - Calories: {st.session_state.state['calories']}
        - Macros: {st.session_state.state['macros']}
        - Restrictions: {st.session_state.state['restrictions']}
        - Cuisine: {st.session_state.state['cuisine']}
        - Meals/day: {st.session_state.state['meals_per_day']}
        - Budget: {st.session_state.state['budget']}

        Shall I generate your weekly meal plan?
        """
        st.session_state.messages.append({"role": "assistant", "content": summary})

    st.rerun()

if not st.session_state.meal_plan and st.session_state.current_key is None and len(st.session_state.messages) > 1:
    st.markdown("### ✅ All details collected. Ready to generate your plan?")
    col1, col2 = st.columns([1,1])

    with col1:
        if st.button("🚀 Generate Meal Plan", use_container_width=True):
            result = meal_planner_graph.invoke(st.session_state.state)
            st.session_state.meal_plan = result["assistant_message"]

    with col2:
        if st.button("🔄 Reset", use_container_width=True):
            reset_app()
if st.session_state.meal_plan:
    st.subheader("Your 7-Day Meal Plan")
    st.markdown(st.session_state.meal_plan)

if st.session_state.meal_plan:
    st.success("✨ Your meal plan is ready above!")
    if st.button("🔄 Start Over", use_container_width=True):
        reset_app()

