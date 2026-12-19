
from agents.database_agent import investigate_database

result = investigate_database()

print("\n========== DATABASE INVESTIGATION ==========\n")

for key, value in result.items():
    print(f"{key}: {value}")
