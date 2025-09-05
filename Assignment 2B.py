import os
import json
import subprocess

# File to store baseline scheduled tasks
BASELINE_FILE = "scheduled_tasks_baseline.json"

def get_scheduled_tasks():
    """
    Uses PowerShell to export scheduled tasks in JSON format.
    Returns a list of task names.
    """
    try:
        # Run PowerShell command to list scheduled tasks
        command = [
            "powershell", 
            "-Command", 
            "Get-ScheduledTask | Select-Object TaskName | ConvertTo-Json"
        ]
        result = subprocess.run(command, capture_output=True, text=True)
        
        if result.returncode != 0:
            print("Error running PowerShell:", result.stderr)
            return []
        
        tasks = json.loads(result.stdout)
        
        # Convert to list of task names (handles single vs. multiple results)
        if isinstance(tasks, list):
            return [t["TaskName"] for t in tasks]
        else:
            return [tasks["TaskName"]]
            
    except Exception as e:
        print("Error:", e)
        return []

def create_baseline():
    """Creates a baseline file with current scheduled tasks."""
    tasks = get_scheduled_tasks()
    with open(BASELINE_FILE, "w") as f:
        json.dump(tasks, f, indent=4)
    print(f"Baseline created with {len(tasks)} tasks.")

def check_for_new_tasks():
    """Compares current tasks against baseline and reports new ones."""
    if not os.path.exists(BASELINE_FILE):
        print("No baseline found. Run create_baseline() first.")
        return
    
    with open(BASELINE_FILE, "r") as f:
        baseline_tasks = json.load(f)
    
    current_tasks = get_scheduled_tasks()
    
    new_tasks = [t for t in current_tasks if t not in baseline_tasks]
    
    if new_tasks:
        print("⚠️ New Scheduled Tasks Found:")
        for t in new_tasks:
            print(" -", t)
    else:
        print("No new scheduled tasks detected.")

# Example usage
if __name__ == "__main__":
    print("1. Creating baseline (first run)...")
    create_baseline()
    
    print("\n2. Checking for new tasks (run again later)...")
    check_for_new_tasks()
