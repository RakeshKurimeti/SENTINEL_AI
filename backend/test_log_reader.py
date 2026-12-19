
from tools.log_reader import read_logs, filter_important_logs

logs = read_logs()

important_logs = filter_important_logs(logs)

print("Total logs:", len(logs))
print("Important logs:", len(important_logs))

for log in important_logs:
    print(log["level"], "-", log["service"], "-", log["message"])
