
from coordinator import run_full_investigation

print("\n========== SENTINEL AI FULL INVESTIGATION ==========\n")

result = run_full_investigation()

print("Incident ID:", result.get("incident_id"))
print("Investigation Status:", result.get("investigation_status"))

print("\n========== AGENT RESULTS ==========\n")

for key, value in result.items():
    if key not in [
        "incident_id",
        "agent_errors",
        "investigation_status",
        "investigation_time"
    ]:
        print(f"\n{key.upper()}:\n")
        print(value)

print("\n========== AGENT ERRORS ==========\n")

for error in result.get("agent_errors", []):
    print(error)

print("\nInvestigation Time:", result.get("investigation_time"))
