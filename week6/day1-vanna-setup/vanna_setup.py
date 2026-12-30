from vanna import Agent, AgentConfig
from vanna.integrations.ollama import OllamaLlmService
from vanna.integrations.sqlite import SqliteRunner
from vanna.integrations.local.agent_memory import DemoAgentMemory
from vanna.integrations.local.file_system_conversation_store import (
    FileSystemConversationStore
)
from vanna.tools.run_sql import RunSqlTool
from vanna.tools.agent_memory import (
    SaveQuestionToolArgsTool,
    SearchSavedCorrectToolUsesTool,
    SaveTextMemoryTool
)
from vanna.core.registry import ToolRegistry
from vanna.core.user import UserResolver, User, RequestContext
from vanna.servers.fastapi import VannaFastAPIServer


# 1. Local user resolver
class LocalUserResolver(UserResolver):

    async def resolve_user(self, request_context: RequestContext) -> User:
        return User(
            id="local-user",
            username="Local User",
            group_memberships=["user"]
        )


# 2. Configure SQLite database
sql_runner = SqliteRunner("data/retail_sales.db")

# 3. Create SQL tool
sql_tool = RunSqlTool(sql_runner=sql_runner)

# 4. Initialize agent memory
agent_memory = DemoAgentMemory()

# 5. Initialize tool registry
tool_registry = ToolRegistry()

# Register SQL and memory tools
tools = [
    sql_tool,
    SaveQuestionToolArgsTool(),
    SearchSavedCorrectToolUsesTool(),
    SaveTextMemoryTool()
]

for tool in tools:
    tool_registry.register_local_tool(
        tool=tool,
        access_groups=["user"]
    )

# 6. Configure Ollama model
llm_service = OllamaLlmService(
    model="qwen2.5:3b",
    host="http://localhost:11434",
    timeout=240,
    num_ctx=8192,
    temperature=0.2
)

# 7. Configure user resolver
user_resolver = LocalUserResolver()

# 8. Configure conversation storage
conversation_store = FileSystemConversationStore(
    base_dir="conversations"
)

# 9. Create Vanna Agent
agent = Agent(
    llm_service=llm_service,
    tool_registry=tool_registry,
    user_resolver=user_resolver,
    agent_memory=agent_memory,
    conversation_store=conversation_store,
    config=AgentConfig(
        max_tool_iterations=10,
        stream_responses=True,
        auto_save_conversations=True,
        temperature=0.2
    )
)

# 10. Create FastAPI application
server = VannaFastAPIServer(agent)
app = server.create_app()


if __name__ == "__main__":
    import uvicorn

    print("Starting Vanna SQL Assistant...")
    print("Model: qwen2.5:3b")
    print("Database: data/retail_sales.db")
    print("Server: http://127.0.0.1:8000")

    uvicorn.run(app, host="127.0.0.1", port=8000)