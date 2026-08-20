import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np
from scheduler import Process, run_fcfs, run_sjf_non_preemptive, run_srtf, run_round_robin, run_priority_non_preemptive
import copy

st.set_page_config(page_title="Process Scheduling Simulator", layout="wide")
st.title("Process Scheduling Simulator with Performance Analytics")

# Sidebar Configuration
st.sidebar.header("Configuration")
algo_choice = st.sidebar.selectbox("Select Scheduling Algorithm", 
    ["FCFS", "SJF (Non-Preemptive)", "SRTF (Preemptive SJF)", "Round Robin", "Priority (Non-Preemptive)"])

quantum = 1
if algo_choice == "Round Robin":
    quantum = st.sidebar.number_input("Time Quantum", min_value=1, value=2)

st.sidebar.subheader("Workload Generation")
num_processes = st.sidebar.number_input("Number of Processes", min_value=1, max_value=20, value=5)
generation_method = st.sidebar.radio("Input Method", ["Random Generation", "Manual Entry"])

if "processes_data" not in st.session_state or st.sidebar.button("Generate New Random Processes"):
    df = pd.DataFrame({
        "PID": range(1, num_processes + 1),
        "Arrival Time": np.random.randint(0, 10, num_processes),
        "Burst Time": np.random.randint(1, 15, num_processes),
        "Priority": np.random.randint(1, 5, num_processes)
    })
    st.session_state.processes_data = df.sort_values("Arrival Time").reset_index(drop=True)

if generation_method == "Random Generation":
    st.subheader("Process Queue (Editable)")
    edited_df = st.data_editor(st.session_state.processes_data, num_rows="dynamic")
else:
    st.subheader("Manual Process Entry")
    if "manual_df" not in st.session_state:
        st.session_state.manual_df = pd.DataFrame({
            "PID": [1, 2, 3],
            "Arrival Time": [0, 1, 2],
            "Burst Time": [5, 3, 8],
            "Priority": [1, 2, 3]
        })
    edited_df = st.data_editor(st.session_state.manual_df, num_rows="dynamic")

if st.button("Run Simulation"):
    processes = []
    for _, row in edited_df.iterrows():
        processes.append(Process(int(row["PID"]), int(row["Arrival Time"]), int(row["Burst Time"]), int(row["Priority"])))
        
    # Deep copy to avoid mutating data if run multiple times
    procs_to_run = copy.deepcopy(processes)
        
    if algo_choice == "FCFS":
        procs, gantt = run_fcfs(procs_to_run)
    elif algo_choice == "SJF (Non-Preemptive)":
        procs, gantt = run_sjf_non_preemptive(procs_to_run)
    elif algo_choice == "SRTF (Preemptive SJF)":
        procs, gantt = run_srtf(procs_to_run)
    elif algo_choice == "Round Robin":
        procs, gantt = run_round_robin(procs_to_run, quantum)
    elif algo_choice == "Priority (Non-Preemptive)":
        procs, gantt = run_priority_non_preemptive(procs_to_run)
        
    # Gantt Chart Visualization
    st.subheader("Interactive Gantt Chart")
    gantt_df = pd.DataFrame(gantt)
    
    if not gantt_df.empty:
        # Calculate duration for horizontal bar chart
        gantt_df["Duration"] = gantt_df["Finish"] - gantt_df["Start"]
        
        fig = px.bar(gantt_df, x="Duration", y="Task", base="Start", color="Resource", 
                     orientation='h', title=f"Gantt Chart - {algo_choice}", text="Resource")
        fig.update_layout(xaxis_title="Time", yaxis_title="Tasks/Processes")
        st.plotly_chart(fig, use_container_width=True)
    
    # Performance Analytics
    st.subheader("Performance Analytics Dashboard")
    results = []
    for p in procs:
        results.append({
            "PID": f"P{p.pid}",
            "Arrival Time": p.arrival_time,
            "Burst Time": p.burst_time,
            "Completion Time": p.completion_time,
            "Turnaround Time": p.turnaround_time,
            "Waiting Time": p.waiting_time,
            "Response Time": p.response_time
        })
        
    res_df = pd.DataFrame(results)
    st.dataframe(res_df, use_container_width=True)
    
    col1, col2, col3 = st.columns(3)
    avg_tat = res_df["Turnaround Time"].mean()
    avg_wt = res_df["Waiting Time"].mean()
    avg_rt = res_df["Response Time"].mean()
    
    col1.metric("Avg Turnaround Time", f"{avg_tat:.2f}")
    col2.metric("Avg Waiting Time", f"{avg_wt:.2f}")
    col3.metric("Avg Response Time", f"{avg_rt:.2f}")
    
    st.subheader("Metrics Comparison per Process")
    fig2 = px.bar(res_df, x="PID", y=["Turnaround Time", "Waiting Time", "Response Time"], barmode="group",
                  title="Performance Metrics per Process")
    st.plotly_chart(fig2, use_container_width=True)
