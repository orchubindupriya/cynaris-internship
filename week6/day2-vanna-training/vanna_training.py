
import asyncio
import json
from pathlib import Path

from vanna.integrations.local.agent_memory import DemoAgentMemory
from vanna.core.tool import ToolContext
from vanna.core.user import User


async def main():
    examples_file = Path("training_examples.json")

    with open(examples_file, "r", encoding="utf-8") as file:
        examples = json.load(file)

    memory = DemoAgentMemory(max_items=10000)

    context = ToolContext(
        user=User(id="retail-analyst", username="Retail Analyst"),
        conversation_id="retail-training",
        request_id="training-001",
        agent_memory=memory
    )

    for example in examples:
        await memory.save_tool_usage(
            question=example["question"],
            tool_name="run_sql",
            args={"sql": example["sql"]},
            context=context,
            success=True
        )
        print("SAVED:", example["question"])

    print("\nTotal training examples:", len(examples))
    print("Vanna training memory loaded successfully!")


if __name__ == "__main__":
    asyncio.run(main())
