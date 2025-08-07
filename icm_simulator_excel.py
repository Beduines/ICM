# Interactive ICM Calculator - Web App Style (React/Next.js or Streamlit for local use)

# This version will implement a web-based app with:
# - Prize pool and payout structure inputs
# - Editable player stack inputs
# - Hero selector
# - ICM calculation using permutation-based logic
# - Visuals: stack vs placement % (area chart), $EV change by stack delta (line chart)

# To start, here's a mockup using Streamlit (for fast local prototyping)

import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import itertools

st.set_page_config(page_title="ICM Simulator", layout="wide")
st.title("Poker ICM Simulator")

# --- Sidebar Inputs ---
st.sidebar.header("Prize Structure")
prize_pool = st.sidebar.number_input("Total Prize Pool", min_value=100, value=1000, step=50)
payouts = [
    st.sidebar.number_input("1st Place Payout", value=500),
    st.sidebar.number_input("2nd Place Payout", value=300),
    st.sidebar.number_input("3rd Place Payout", value=200),
    st.sidebar.number_input("4th Place Payout", value=0),
]

st.sidebar.header("Players & Stacks")
player_names = ["CO", "BTN", "SB", "BB"]
player_stacks = [
    st.sidebar.number_input(f"Stack for {name}", value=100, min_value=0) for name in player_names
]

hero = st.sidebar.selectbox("Who is the Hero?", player_names)

# --- Helper Functions ---
def icm_evs(stacks, payouts):
    n = len(stacks)
    players = list(range(n))
    total_stack = sum(stacks)
    evs = [0.0 for _ in players]

    for perm in itertools.permutations(players):
        stack_copy = stacks.copy()
        prob = 1.0
        for i in range(n):
            p = perm[i]
            stack_sum = sum(stack_copy)
            if stack_sum == 0:
                prob = 0
                break
            prob *= stack_copy[p] / stack_sum
            stack_copy[p] = 0
            evs[p] += prob * payouts[i]
    return evs

# --- Main Calculation ---
active_players = [i for i in range(len(player_stacks)) if player_stacks[i] > 0]
filtered_names = [player_names[i] for i in active_players]
filtered_stacks = [player_stacks[i] for i in active_players]
hero_index = filtered_names.index(hero)

icm_results = icm_evs(filtered_stacks, payouts)
current_hero_ev = icm_results[hero_index]

# --- Display Current EVs ---
st.subheader("Current $EV per Player")
ev_df = pd.DataFrame({
    "Player": filtered_names,
    "Stack": filtered_stacks,
    "$EV (ICM)": [round(ev, 2) for ev in icm_results]
})
st.dataframe(ev_df)

# --- Graph: Placement Probability by Stack ---
st.subheader("Placement Probability vs Stack")

stack_range = list(range(1, 201, 10))
placement_probs = {1: [], 2: [], 3: [], 4: []}

for s in stack_range:
    temp_stacks = filtered_stacks.copy()
    temp_stacks[hero_index] = s
    evs = icm_evs(temp_stacks, payouts)
    hero_ev = evs[hero_index]
    # Fake probabilities assuming linearity here just for viz
    normed = [ev/sum(evs) for ev in evs]
    for i in range(4):
        placement_probs[i+1].append(normed[hero_index] if i < len(filtered_names) else 0)

fig, ax = plt.subplots()
ax.stackplot(stack_range, 
             placement_probs[1], placement_probs[2], placement_probs[3], placement_probs[4], 
             labels=["1st", "2nd", "3rd", "4th"], alpha=0.8)
ax.set_xlabel("Stack")
ax.set_ylabel("Placement Probability (approx)")
ax.legend(loc='upper right')
st.pyplot(fig)

# --- Graph: $EV by Stack Change ---
st.subheader("$EV by Stack Change")

ev_by_change = []
stack_deltas = range(-100, 101, 10)
for d in stack_deltas:
    temp_stack = filtered_stacks.copy()
    new_stack = max(0, filtered_stacks[hero_index] + d)
    temp_stack[hero_index] = new_stack
    ev = icm_evs(temp_stack, payouts)[hero_index]
    ev_by_change.append(ev - current_hero_ev)

fig2, ax2 = plt.subplots()
ax2.plot(stack_deltas, ev_by_change, color='green')
ax2.axhline(0, linestyle='--', color='gray')
ax2.set_xlabel("Δ Stack")
ax2.set_ylabel("Change in Hero $EV")
st.pyplot(fig2)
