
from agents.infrastructure_agent import investigate_infrastructure

result = investigate_infrastructure()

print("\n========== INFRASTRUCTURE INVESTIGATION ==========\n")

for key, value in result.items():
    print(f"{key}: {value}")
