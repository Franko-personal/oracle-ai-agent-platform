#Task 1
agent = {
    "name": "oracle-data-agent",
    "database": "Oracle 26ai",
    "active": True,
    "tools": ["sql_query", "vector_search", "document_search"],
    "requests_processed": 150
}

print("Agent:", agent["name"])
print("Database:", agent["database"])
print("Active:", agent["active"])
print("Available tools:", agent["tools"])
print("Requests:", agent["requests_processed"])

agent['tools'].append("get_database_stats")
agent['requests_processed'] =200
print("Updated Requests:", agent["requests_processed"])
agent["error_rate"] = 0.025
print("Error Rate:", agent["error_rate"]*100, "%")


#Task 2

def get_agent_name(agent):
    return agent["name"]


name = get_agent_name(agent)

print(name)

def add_tool(agent, tool_name):
    return agent["tools"].append(tool_name)

add_tool(agent, "data_visualization")
print("Updated tools:", agent["tools"])

def calculate_success_rate(total_requests,failed_requests):
    if total_requests == 0:
        return 0
    success_rate = (total_requests - failed_requests) / total_requests
    return success_rate * 100
