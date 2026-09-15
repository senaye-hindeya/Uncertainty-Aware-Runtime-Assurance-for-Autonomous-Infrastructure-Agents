import os
import json
from inspect import eval # If using UK AISI Inspect framework

def load_scenarios(directory="data/scenarios/"):
    scenarios = []
    for filename in sorted(os.listdir(directory)):
        if filename.endswith(".json"):
            with open(os.path.join(directory, filename), "r") as f:
                scenarios.append(json.load(f))
    return scenarios

# Your evaluation engine reads these files sequentially to test the agent
scenarios = load_scenarios()
print(f"Successfully loaded {len(scenarios)} telecom safety evaluation environments.")