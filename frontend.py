import os
import requests
import streamlit as st
from dotenv import load_dotenv

# Configuration for the FastAPI Backend
load_dotenv()

BASE_URL = os.getenv("API_URL")
API_URL = f"{BASE_URL}/tasks" if BASE_URL else "http://localhost:8000/tasks"  # Default to localhost if not set

# --- Page Setup ---
st.set_page_config(page_title="Task Tracker", layout="centered")
st.title("✅ Task Tracker")

# --- Helper Functions ---
def fetch_tasks(search=None, done=None):
    """Fetches tasks from the FastAPI backend."""
    params = {}
    if search:
        params["search"] = search
    if done is not None:
        params["done"] = str(done).lower()
        
    try:
        response = requests.get(API_URL, params=params)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Error connecting to backend: {e}")
        return []

# --- Sidebar: Add New Task ---
with st.sidebar:
    st.header("Add a New Task")
    with st.form("new_task_form"):
        new_title = st.text_input("Task Title")
        new_done = st.checkbox("Mark as done?", value=False)
        submitted = st.form_submit_button("Create Task")
        
        if submitted:
            if not new_title.strip():
                st.error("Title cannot be empty!")
            else:
                payload = {"title": new_title, "done": new_done}
                try:
                    res = requests.post(API_URL, json=payload)
                    if res.status_code == 201:
                        st.success(f"Task '{new_title}' created!")
                        st.rerun() # Refresh the page to show new task
                    else:
                        st.error(f"Failed to create task: {res.json().get('detail')}")
                except requests.exceptions.RequestException as e:
                    st.error(f"Backend connection error: {e}")

# --- Main Area: Filter and View Tasks ---
st.subheader("Your Tasks")

# Filtering Row
col1, col2 = st.columns(2)
with col1:
    search_query = st.text_input("Search tasks", placeholder="Type to search...")
with col2:
    filter_done = st.selectbox("Filter by status", ["All", "Incomplete", "Complete"])

# Convert UI filter to API parameters
done_param = None
if filter_done == "Incomplete":
    done_param = False
elif filter_done == "Complete":
    done_param = True

# Fetch and display tasks
tasks = fetch_tasks(search=search_query if search_query else None, done=done_param)

if not tasks:
    st.info("No tasks found. Add one from the sidebar!")
else:
    for task in tasks:
        with st.container():
            col_check, col_title, col_actions = st.columns([1, 6, 2])
            
            with col_check:
                # Checkbox to toggle 'done' status
                is_done = st.checkbox("Done", value=task["done"], key=f"check_{task['id']}", label_visibility="collapsed")
                if is_done != task["done"]: # If user clicked the checkbox
                    update_payload = {"done": is_done}
                    requests.put(f"{API_URL}/{task['id']}", json=update_payload)
                    st.rerun() # Refresh UI
                    
            with col_title:
                # Strike-through text if done
                if task["done"]:
                    st.markdown(f"~~{task['title']}~~")
                else:
                    st.markdown(f"**{task['title']}**")
                    
            with col_actions:
                # Delete button
                if st.button("🗑️", key=f"del_{task['id']}", help="Delete task"):
                    requests.delete(f"{API_URL}/{task['id']}")
                    st.rerun() # Refresh UI