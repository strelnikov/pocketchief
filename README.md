# High-Level Architecture Diagram

```
User Interface (Console Loop)
          |
          v
AI Agent (LangGraph Agent)
  - LLM: Claude-3.7-Sonnet (Anthropic)
  - State: Message history for memory
  - Tools: Bound functions that make HTTP calls
          |
          v
MCP Server (FastAPI)
  - Endpoints: /recipe_finder, /create_shopping_list, /add_to_shopping_list, /get_shopping_list
  - Data: Pandas DataFrame loaded from recipes.csv
  - State: In-memory dict for shopping lists (simple for MVP)
```

# Key Technical Choices

- Agent Framework: LangGraph\
LangGraph's graph-based workflow, tool integration, and memory via checkpointers make it ideal for this agentic MVP, regardless of the LLM.

- Model: Claude-3.5-Sonnet (Anthropic)\
Selected for its strong reasoning and tool-calling capabilities, per the user's request. It handles meal planning and conversational memory well, integrating seamlessly with LangChain.

- MCP Server: FastAPI\
Exposes tools as RESTful APIs, ensuring interoperability and extensibility. This aligns with the requirement for a structured, robust system.

- Dataset Handling\
The provided `recipes.csv` lacks a keywords column, so the `recipe_finder` tool searches the name and ingredients fields for dietary goal matches (e.g., "vegetarian" avoids meat-related terms). Ingredients are parsed from a comma-separated string into a list. This is a simplification, as advanced NLP or predefined tags would improve accuracy but are out of scope for a 4-hour MVP.
Simplifications:

- Recipe Filtering: Uses string matching in name and ingredients for dietary goals (e.g., "vegetarian" excludes recipes with meat terms like "hovězí"). No advanced semantic search.
- Shopping List: In-memory dict, no persistence or multi-user support.
- Meal Plan: One meal per day, randomly sampled from matching recipes.
- Error Handling: Minimal, assumes valid inputs.
- No Auth/Security: FastAPI server is local and unsecured for MVP.

# Demo
https://youtu.be/1U2FRhgr3KA

## Source Code
Build on Python 3.13.7 (with `uv`) 

Create an env and install requirements
`uv pip install -r requirements.txt --prerelease=allow`
`pip install --pre -r requirements.txt`

> --pre is required as release of LangGraph v1.0 is planned in October 2025 :)

Provide `ANTHROPIC_API_KEY=your_anthropic_api_key_here`

Run the MCP server first (`uvicorn mcp:app --reload`), then the agent script (`uv run agent.py` or `python agent.py`). 
The `recipes.csv` file should be in the working directory.


# Notes
The filtering logic is simplistic due to the 4-hour constraint and lack of keywords. Extend DIETARY_FILTERS for more dietary goals as needed.

Environment variables should be loaded using a `.env` file


MCP server could be built to full specification to leverage all its features like tools, templates, MCP inspector, etc.
- https://modelcontextprotocol.io/docs/getting-started/intro
- https://gofastmcp.com/getting-started/welcome

In production environments 
- context window might be a limitation, which can be solved with some techniques
- unit & integration tests should be heavily implemented (as they are essential, not optional)
