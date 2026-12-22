from mcp.server.mcpserver import MCPServer

mcp = MCPServer(
    "kimai",
    instructions=(
        "Tools for the Kimai time-tracking system: manage customers, projects, activities, users and teams, "
        "record time, and report on time by user, project, activity or team. Dates are YYYY-MM-DD "
        "(or ISO datetime) in the Kimai user's timezone. Write tools only work when the server is not READ_ONLY; "
        "deletes require confirm=true."
    ),
)
