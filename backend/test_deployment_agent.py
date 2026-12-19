
from agents.deployment_agent import investigate_deployment

result = investigate_deployment()

print("\n========== DEPLOYMENT INVESTIGATION ==========\n")

for key, value in result.items():
    print(f"{key}: {value}")
