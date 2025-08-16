import asyncio
import os
from dotenv import load_dotenv
from openai import AsyncOpenAI
from agents import Agent, OpenAIChatCompletionsModel, Runner, set_tracing_disabled, RunConfig, RunContextWrapper, function_tool
from pydantic import BaseModel
from typing import List, Dict

load_dotenv()
GEMINI_MODEL="gemini-2.0-flash"
GEMINI_API_KEY = os.getenv("API_KEY")
GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"

set_tracing_disabled(disabled=True)

client = AsyncOpenAI(
    api_key=GEMINI_API_KEY,
    base_url=GEMINI_BASE_URL
)

inventory: List[Dict] = []

@function_tool
def inventory_tool(operation: str, item_id: int, item_name: str = None, quantity: int = None):
    """Perform inventory operations: add, update, or delete an item."""
    global inventory

    if operation == "add":
        inventory.append({"id": item_id, "name": item_name, "quantity": quantity})
        return f" Item added: {item_name} (ID: {item_id}, Qty: {quantity})"

    elif operation == "update":
        for item in inventory:
            if item["id"] == item_id:
                if item_name:
                    item["name"] = item_name
                if quantity is not None:
                    item["quantity"] = quantity
                return f" Item updated: {item}"
        return f" No item found with ID {item_id}."

    elif operation == "delete":
        for item in inventory:
            if item["id"] == item_id:
                inventory.remove(item)
                return f" Item deleted (ID: {item_id})"
        return f" No item found with ID {item_id}."

    else:
        return "Invalid operation. Use add, update, or delete."

inventory_agent = Agent(
    name="InventoryAgent",
    instructions=(
        "You are an inventory manager. "
        "When the user asks to add, update, or delete, ALWAYS call the `inventory_tool`. "
        "Never just describe the action. you must call the tool."
    ),
    model = OpenAIChatCompletionsModel(
    model=GEMINI_MODEL,
    openai_client=client
    ),
    tools=[inventory_tool]  
)

async def main():
    result = await Runner.run(
        starting_agent=inventory_agent,
        input="delete item with ID 1, name 'Laptop' to 'computer', quantity 10.",
    )

    print("\n--- Final Output ---")
    print(result.final_output)

    print("\n--- Current Inventory ---")
    print(inventory)   

if __name__ == "__main__":
    asyncio.run(main())

