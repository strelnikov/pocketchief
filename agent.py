import requests
from langchain_core.tools import tool
from langchain_anthropic import ChatAnthropic
from langchain.agents import create_agent
from langgraph.checkpoint.memory import MemorySaver
from langchain_core.messages import HumanMessage, SystemMessage

import os

os.environ["ANTHROPIC_API_KEY"] = "sk-your_anthropic_api_key_here"

MCP_SERVER_URL = "http://127.0.0.1:8000"


# Define tools as LangChain tools that call the MCP server
@tool
def recipe_finder(dietary_goal: str) -> list:
    """Find suitable recipes based on the dietary goal."""
    response = requests.post(
        f"{MCP_SERVER_URL}/recipe_finder", json={"dietary_goal": dietary_goal}
    )
    return response.json()


@tool
def create_shopping_list() -> str:
    """Create a new shopping list and return the list_id."""
    response = requests.post(f"{MCP_SERVER_URL}/create_shopping_list")
    return response.json()["list_id"]


@tool
def add_to_shopping_list(list_id: str, ingredients: list[str]) -> bool:
    """Add ingredients to the specified shopping list."""
    response = requests.post(
        f"{MCP_SERVER_URL}/add_to_shopping_list",
        json={"list_id": list_id, "ingredients": ingredients},
    )
    return response.json()["success"]


@tool
def get_shopping_list(list_id: str) -> list:
    """Retrieve the current shopping list by list_id."""
    response = requests.get(f"{MCP_SERVER_URL}/get_shopping_list/{list_id}")
    return response.json()["ingredients"]


tools = [recipe_finder, create_shopping_list, add_to_shopping_list, get_shopping_list]

# LLM: Using Anthropic's Claude model
llm = ChatAnthropic(model="claude-3-7-sonnet-20250219")

# System prompt for agent behavior
system_message = SystemMessage(
    content="""
            Jste 'Šéfkuchař v kapse', AI agent pro plánování jídel.
            Začněte tím, že se zeptáte uživatele na jeho dietní cíl (např. 'nízký obsah sacharidů', 'vegetariánské', 'vysoký obsah bílkovin') a počet dní pro plán.
            Jakmile budou poskytnuty, naplánujte kroky:
            1. Vytvořte nákupní seznam.
            2. Pro každý den najděte vhodný recept pomocí recipe_finder.
            3. Přidejte ingredience receptu do nákupního seznamu.
            4. Prezentujte jídelní plán (den: název receptu a instrukce) a celý nákupní seznam.
            Zapamatujte si list_id a předchozí kontext pro následné dotazy, jako je nahrazení receptu (najít nový, aktualizovat seznam).
            Buďte stručný a užitečný.
            """
)

# Create agent with memory
memory = MemorySaver()
app = create_agent(llm, tools, checkpointer=memory, prompt=system_message)

# Config for thread/memory
config = {"configurable": {"thread_id": "meal_plan_thread"}}

# Conversation loop
print("Assistant: Ahoj! Jaký je váš dietní cíl a na kolik dní chcete jídelní plán?")
try:

    while True:
        user_input = input("User: ")
        if user_input.lower() == "exit":
            break

        # Stream the agent's response
        for event in app.stream(
            {"messages": [HumanMessage(content=user_input)]},
            config,
            stream_mode="values",
        ):
            message = event["messages"][-1]
            if message.content:
                print("Assistant:", message.content)
except KeyboardInterrupt:
    print("Bye ...")
