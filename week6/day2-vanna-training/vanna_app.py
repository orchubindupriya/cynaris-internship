import asyncio

from vanna.integrations.local.agent_memory import DemoAgentMemory
from vanna.core.tool.models import ToolContext
from vanna.core.user.models import User


async def main():
    memory = DemoAgentMemory(max_items=10000)

    user = User(
        id="local-user",
        username="Local User",
        group_memberships=["user"]
    )

    context = ToolContext(
        user=user,
        conversation_id="schema-test",
        request_id="test-001",
        agent_memory=memory
    )

    schema_memory = """
    DATABASE: retail_sales.db
    TABLE: retail_sales
    COLUMNS: Order_ID, Product, Category, City,
    Quantity, Unit_Price, Total_Sales.
    Total revenue is SUM(Total_Sales).
    """

    await memory.save_text_memory(
        content=schema_memory,
        context=context
    )

    results = await memory.search_text_memories(
        query="What are the total sales?",
        context=context,
        limit=5,
        similarity_threshold=0.7
    )

    print("Schema memory search results:", len(results))

    for result in results:
        print("Similarity:", result.similarity_score)
        print("Memory:", result.memory.content)


asyncio.run(main())