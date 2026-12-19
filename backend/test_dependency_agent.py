
from agents.dependency_agent import investigate_dependencies

result = investigate_dependencies()

print("\n========== DEPENDENCY INVESTIGATION ==========\n")

for key, value in result.items():
    print(f"{key}: {value}")
