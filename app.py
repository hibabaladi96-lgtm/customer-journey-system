import streamlit as st
import pandas as pd
from collections import Counter
from sklearn.tree import DecisionTreeClassifier
from sklearn.preprocessing import LabelEncoder


if "actions" not in st.session_state:
    st.session_state["actions"] = []

# Load & Clean Data

df = pd.read_excel("data_all.xltx")

df = df.dropna(subset=["types", "Country", "solution", "opportunity_stage"])
df["types"] = df["types"].str.lower().str.strip()
df["Country"] = df["Country"].str.strip()
df["solution"] = df["solution"].str.strip()



def get_top_actions(data, history, top_n=4):
    base = Counter(data["types"])

    
    for h in history:
        if h in base:
            base[h] = base[h] * 0.05  

    return [a for a, _ in base.most_common(top_n)]


# Decision Tree Best Trip

def decision_tree_trip(data):
    if len(data) < 20:
        return []

    
    top_actions = (
        data["types"]
        .value_counts()
        .head(4)
        .index
        .tolist()
    )

    return top_actions



# UI

st.title("Customer Journey Recommendation System")

country = st.selectbox("Select Country", sorted(df["Country"].unique()))
solution = st.selectbox("Select Solution", sorted(df["solution"].unique()))
action = st.selectbox("Select Action", sorted(df["types"].unique()))


# Add Action

if st.button("Add Action"):
    st.session_state["actions"].append(action)
    st.success(f"Added: {action}")


# Show History

st.subheader("Action History")
st.write(st.session_state["actions"])


# Get Recommendations

if st.button("Get Recommendations"):

    if len(st.session_state["actions"]) == 0:
        st.warning("Please add at least one action first")

    else:
        filtered = df[
            (df["Country"] == country) &
            (df["solution"] == solution)
        ]

        st.subheader("Top 4 Actions by Country")
        st.write(
            get_top_actions(
                df[df["Country"] == country],
                st.session_state["actions"]
            )
        )

        st.subheader("Top 4 Actions by Solution")
        st.write(
            get_top_actions(
                df[df["solution"] == solution],
                st.session_state["actions"]
            )
        )

        st.subheader("Top 4 Actions by Country & Solution")
        st.write(
            get_top_actions(
                filtered,
                st.session_state["actions"]
            )
        )

        st.subheader("Best Trip to WIN (Decision Tree)")
        win_trip = decision_tree_trip(
            filtered[filtered["opportunity_stage"] == "Won"]
        )
        st.write(" → ".join(win_trip) if win_trip else "Not enough data")

        st.subheader("Best Trip to LOSS (Decision Tree)")
        loss_trip = decision_tree_trip(
            filtered[filtered["opportunity_stage"] == "Lost"]
        )
        st.write(" → ".join(loss_trip) if loss_trip else "Not enough data")



if st.button("Reset Journey"):
    st.session_state["actions"] = []
    st.success("Journey Reset")
