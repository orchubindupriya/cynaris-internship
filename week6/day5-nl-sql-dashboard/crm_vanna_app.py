
import asyncio
import json
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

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
from vanna.core.user import (
    UserResolver, User, RequestContext
)
from vanna.core.tool import ToolContext


# -------------------------------------------------
# 1. Project paths
# -------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "crm_database.db"
TRAINING_PATH = BASE_DIR / "training_examples.json"

if not DB_PATH.exists():
    raise FileNotFoundError(f"CRM database not found: {DB_PATH}")


# -------------------------------------------------
# 2. User resolver
# -------------------------------------------------

class LocalUserResolver(UserResolver):

    async def resolve_user(
        self, request_context: RequestContext
    ) -> User:

        return User(
            id="crm-analyst",
            username="CRM Analyst",
            group_memberships=["user"]
        )


# -------------------------------------------------
# 3. Load five training examples
# -------------------------------------------------

with open(TRAINING_PATH, "r", encoding="utf-8") as file:
    training_examples = json.load(file)

if len(training_examples) != 5:
    raise ValueError("Expected exactly 5 CRM training examples")


# -------------------------------------------------
# 4. Initialize Vanna memory
# -------------------------------------------------

agent_memory = DemoAgentMemory(max_items=10000)

training_context = ToolContext(
    user=User(
        id="crm-analyst",
        username="CRM Analyst"
    ),
    conversation_id="crm-training",
    request_id="crm-training-001",
    agent_memory=agent_memory
)


async def train_agent():

    for example in training_examples:

        await agent_memory.save_tool_usage(
            question=example["question"],
            tool_name="run_sql",
            args={"sql": example["sql"]},
            context=training_context,
            success=True
        )

        print("TRAINED:", example["question"])

    print("Total training examples:", len(training_examples))


asyncio.run(train_agent())


# -------------------------------------------------
# 5. Configure SQL database
# -------------------------------------------------

sql_runner = SqliteRunner(str(DB_PATH))

sql_tool = RunSqlTool(
    sql_runner=sql_runner
)


# -------------------------------------------------
# 6. Register tools
# -------------------------------------------------

tool_registry = ToolRegistry()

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


# -------------------------------------------------
# 7. Configure Ollama
# -------------------------------------------------

llm_service = OllamaLlmService(
    model="qwen2.5:3b",
    host="http://localhost:11434",
    timeout=240,
    num_ctx=8192,
    temperature=0.2
)


# -------------------------------------------------
# 8. Create Vanna Agent
# -------------------------------------------------

user_resolver = LocalUserResolver()

conversation_store = FileSystemConversationStore(
    base_dir=str(BASE_DIR / "conversations")
)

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


# -------------------------------------------------
# 9. FastAPI application
# -------------------------------------------------

app = FastAPI(
    title="CRM Natural Language SQL Analyst",
    description="Ask CRM questions using natural language.",
    version="1.0.0"
)


class SQLAnalystRequest(BaseModel):
    question: str


@app.get("/")
async def home():

    return {
        "message": "CRM Natural Language SQL Analyst is running",
        "database": DB_PATH.name,
        "training_examples": len(training_examples)
    }


@app.get("/health")
async def health():

    return {
        "status": "healthy",
        "database_exists": DB_PATH.exists(),
        "model": "qwen2.5:3b"
    }


@app.post("/cia/sql-analyst")
async def sql_analyst(request: SQLAnalystRequest):

    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )

    request_context = RequestContext(
        headers={},
        remote_addr="127.0.0.1"
    )

    try:

        user = await user_resolver.resolve_user(
            request_context
        )

        components = []

        async for component in agent.send_message(
            request_context=request_context,
            message=question,
            conversation_id="crm-api-session"
        ):

            components.append(
                component.model_dump(mode="json")
            )

        return {
            "question": question,
            "status": "success",
            "components": components
        }

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# -------------------------------------------------
# 10. Start application
# -------------------------------------------------

if __name__ == "__main__":

    import uvicorn

    print("Starting CRM Natural Language SQL Analyst")
    print("Database:", DB_PATH)
    print("Model: qwen2.5:3b")
    print("Endpoint: http://127.0.0.1:8000/cia/sql-analyst")

    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000
    )
