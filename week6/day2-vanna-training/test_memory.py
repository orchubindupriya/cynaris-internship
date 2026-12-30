import asyncio
import json

from vanna.integrations.local.agent_memory import DemoAgentMemory
from vanna.core.tool import ToolContext
from vanna.core.user import User


async def main():
    memory = DemoAgentMemory(max_items=10000)

    user = User(
        id="local-user",
        username="Local User",
        group_memberships=["user"]
    )

    context = ToolContext(
        user=user,
        conversation_id="retail-training",
        request_id="memory-test",
        agent_memory=memory
    )

    with open("training_examples.json", encoding="utf-8") as file:
        examples = json.load(file)

    for example in examples:
        await memory.save_tool_usage(
            question=example["question"],
            tool_name="run_sql",
            args={"sql": example["sql"]},
            context=context,
            success=True
        )

    print("Saved memories:", len(await memory.get_recent_memories(context, limit=10)))

    results = await memory.search_similar_usage(
        question="What are the total sales?",
        context=context,
        limit=10,
        similarity_threshold=0.7,
        tool_name_filter="run_sql"
    )

    print("\nMatching results:")
    for result in results:
        print(result.memory.question, result.similarity_score)


asyncio.run(main())