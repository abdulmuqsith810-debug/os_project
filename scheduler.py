class Process:
    def __init__(self, pid, arrival_time, burst_time, priority=0):
        self.pid = pid
        self.arrival_time = arrival_time
        self.burst_time = burst_time
        self.remaining_time = burst_time
        self.priority = priority
        self.start_time = -1
        self.completion_time = 0
        self.turnaround_time = 0
        self.waiting_time = 0
        self.response_time = -1

def run_fcfs(processes):
    processes.sort(key=lambda x: x.arrival_time)
    current_time = 0
    gantt = []
    
    for p in processes:
        if current_time < p.arrival_time:
            gantt.append({"Task": "Idle", "Start": current_time, "Finish": p.arrival_time, "Resource": "Idle"})
            current_time = p.arrival_time
            
        p.start_time = current_time
        p.response_time = p.start_time - p.arrival_time
        
        gantt.append({"Task": f"P{p.pid}", "Start": current_time, "Finish": current_time + p.burst_time, "Resource": f"P{p.pid}"})
        
        current_time += p.burst_time
        p.completion_time = current_time
        p.turnaround_time = p.completion_time - p.arrival_time
        p.waiting_time = p.turnaround_time - p.burst_time
        
    return processes, gantt

def run_sjf_non_preemptive(processes):
    processes.sort(key=lambda x: x.arrival_time)
    current_time = 0
    completed = 0
    n = len(processes)
    gantt = []
    is_completed = [False] * n
    
    while completed != n:
        available = []
        for i in range(n):
            if processes[i].arrival_time <= current_time and not is_completed[i]:
                available.append((processes[i], i))
                
        if not available:
            next_arrival = min([p.arrival_time for i, p in enumerate(processes) if not is_completed[i]])
            gantt.append({"Task": "Idle", "Start": current_time, "Finish": next_arrival, "Resource": "Idle"})
            current_time = next_arrival
            continue
            
        available.sort(key=lambda x: (x[0].burst_time, x[0].arrival_time))
        p, idx = available[0]
        
        p.start_time = current_time
        p.response_time = p.start_time - p.arrival_time
        gantt.append({"Task": f"P{p.pid}", "Start": current_time, "Finish": current_time + p.burst_time, "Resource": f"P{p.pid}"})
        
        current_time += p.burst_time
        p.completion_time = current_time
        p.turnaround_time = p.completion_time - p.arrival_time
        p.waiting_time = p.turnaround_time - p.burst_time
        
        is_completed[idx] = True
        completed += 1
        
    return processes, gantt

def run_srtf(processes):
    processes.sort(key=lambda x: x.arrival_time)
    current_time = 0
    completed = 0
    n = len(processes)
    gantt = []
    is_completed = [False] * n
    prev_process = None
    start_gantt = 0
    
    while completed != n:
        idx = -1
        min_remaining = float('inf')
        for i in range(n):
            if processes[i].arrival_time <= current_time and not is_completed[i]:
                if processes[i].remaining_time < min_remaining:
                    min_remaining = processes[i].remaining_time
                    idx = i
                elif processes[i].remaining_time == min_remaining:
                    if processes[i].arrival_time < processes[idx].arrival_time:
                        idx = i
                        
        if idx != -1:
            p = processes[idx]
            if prev_process != p:
                if prev_process is not None:
                    gantt.append({"Task": f"P{prev_process.pid}", "Start": start_gantt, "Finish": current_time, "Resource": f"P{prev_process.pid}"})
                elif start_gantt < current_time:
                    gantt.append({"Task": "Idle", "Start": start_gantt, "Finish": current_time, "Resource": "Idle"})
                start_gantt = current_time
                prev_process = p
                if p.start_time == -1:
                    p.start_time = current_time
                    p.response_time = p.start_time - p.arrival_time
                    
            p.remaining_time -= 1
            current_time += 1
            
            if p.remaining_time == 0:
                p.completion_time = current_time
                p.turnaround_time = p.completion_time - p.arrival_time
                p.waiting_time = p.turnaround_time - p.burst_time
                is_completed[idx] = True
                completed += 1
        else:
            if prev_process is not None:
                gantt.append({"Task": f"P{prev_process.pid}", "Start": start_gantt, "Finish": current_time, "Resource": f"P{prev_process.pid}"})
                start_gantt = current_time
                prev_process = None
            current_time += 1
            
    if prev_process is not None:
        gantt.append({"Task": f"P{prev_process.pid}", "Start": start_gantt, "Finish": current_time, "Resource": f"P{prev_process.pid}"})
        
    return processes, gantt

def run_round_robin(processes, quantum):
    processes.sort(key=lambda x: x.arrival_time)
    current_time = 0
    completed = 0
    n = len(processes)
    gantt = []
    
    queue = []
    is_in_queue = [False] * n
    idx = 0
    
    if processes[0].arrival_time > current_time:
        current_time = processes[0].arrival_time
        gantt.append({"Task": "Idle", "Start": 0, "Finish": current_time, "Resource": "Idle"})
        
    while idx < n and processes[idx].arrival_time <= current_time:
        queue.append(idx)
        is_in_queue[idx] = True
        idx += 1
        
    while completed != n:
        if not queue:
            next_arrival = processes[idx].arrival_time
            gantt.append({"Task": "Idle", "Start": current_time, "Finish": next_arrival, "Resource": "Idle"})
            current_time = next_arrival
            while idx < n and processes[idx].arrival_time <= current_time:
                queue.append(idx)
                is_in_queue[idx] = True
                idx += 1
            continue
            
        curr_idx = queue.pop(0)
        p = processes[curr_idx]
        
        if p.start_time == -1:
            p.start_time = current_time
            p.response_time = p.start_time - p.arrival_time
            
        time_to_run = min(p.remaining_time, quantum)
        gantt.append({"Task": f"P{p.pid}", "Start": current_time, "Finish": current_time + time_to_run, "Resource": f"P{p.pid}"})
        
        current_time += time_to_run
        p.remaining_time -= time_to_run
        
        while idx < n and processes[idx].arrival_time <= current_time:
            queue.append(idx)
            is_in_queue[idx] = True
            idx += 1
            
        if p.remaining_time == 0:
            p.completion_time = current_time
            p.turnaround_time = p.completion_time - p.arrival_time
            p.waiting_time = p.turnaround_time - p.burst_time
            completed += 1
        else:
            queue.append(curr_idx)
            
    return processes, gantt

def run_priority_non_preemptive(processes):
    processes.sort(key=lambda x: x.arrival_time)
    current_time = 0
    completed = 0
    n = len(processes)
    gantt = []
    is_completed = [False] * n
    
    while completed != n:
        available = []
        for i in range(n):
            if processes[i].arrival_time <= current_time and not is_completed[i]:
                available.append((processes[i], i))
                
        if not available:
            next_arrival = min([p.arrival_time for i, p in enumerate(processes) if not is_completed[i]])
            gantt.append({"Task": "Idle", "Start": current_time, "Finish": next_arrival, "Resource": "Idle"})
            current_time = next_arrival
            continue
            
        available.sort(key=lambda x: (x[0].priority, x[0].arrival_time))
        p, idx = available[0]
        
        p.start_time = current_time
        p.response_time = p.start_time - p.arrival_time
        gantt.append({"Task": f"P{p.pid}", "Start": current_time, "Finish": current_time + p.burst_time, "Resource": f"P{p.pid}"})
        
        current_time += p.burst_time
        p.completion_time = current_time
        p.turnaround_time = p.completion_time - p.arrival_time
        p.waiting_time = p.turnaround_time - p.burst_time
        
        is_completed[idx] = True
        completed += 1
        
    return processes, gantt
