from fastapi import FastAPI, Body
import pandas as pd
from uuid import uuid4
from typing import List, Dict

app = FastAPI()

# Load dataset
df = pd.read_csv("data/Recipes.csv")

# In-memory shopping lists: dict of list_id to list of ingredients
shopping_lists: Dict[str, List[str]] = {}

# Simple dietary goal mapping for filtering (extend as needed)
DIETARY_FILTERS = {
    "vegetarian": ["hovězí", "maso", "sádlo"],  # Terms to exclude
    "low-carb": ["mouka", "cukr", "rohlíky", "knedlík"],  # Avoid high-carb ingredients
    "high-protein": ["hovězí", "vejce"],  # Favor protein-rich ingredients
}


@app.post("/recipe_finder")
def recipe_finder(criteria: Dict = Body(...)) -> List[Dict]:
    dietary_goal = criteria.get("dietary_goal", "").lower()
    matching_recipes = df

    # Filter based on dietary goal
    if dietary_goal in DIETARY_FILTERS:
        if dietary_goal == "vegetarian":
            # Exclude recipes with non-vegetarian ingredients
            exclude_terms = DIETARY_FILTERS["vegetarian"]
            matching_recipes = df[
                ~df["ingredients"].str.contains(
                    "|".join(exclude_terms), case=False, na=False
                )
                & ~df["name"].str.contains(
                    "|".join(exclude_terms), case=False, na=False
                )
            ]
        elif dietary_goal == "low-carb":
            # Exclude high-carb ingredients
            exclude_terms = DIETARY_FILTERS["low-carb"]
            matching_recipes = df[
                ~df["ingredients"].str.contains(
                    "|".join(exclude_terms), case=False, na=False
                )
            ]
        elif dietary_goal == "high-protein":
            # Favor recipes with protein-rich ingredients
            include_terms = DIETARY_FILTERS["high-protein"]
            matching_recipes = df[
                df["ingredients"].str.contains(
                    "|".join(include_terms), case=False, na=False
                )
            ]

    # Sample up to 5 recipes (agent will select)
    sampled = matching_recipes.sample(min(5, len(matching_recipes)))
    recipes = []
    for _, row in sampled.iterrows():
        ingredients = (
            row["ingredients"].split(", ")
            if isinstance(row["ingredients"], str)
            else []
        )
        recipes.append(
            {
                "name": row["name"],
                "ingredients": ingredients,
                "instructions": row["steps"],
            }
        )
    return recipes


@app.post("/create_shopping_list")
def create_shopping_list() -> Dict:
    list_id = str(uuid4())
    shopping_lists[list_id] = []
    return {"list_id": list_id}


@app.post("/add_to_shopping_list")
def add_to_shopping_list(data: Dict = Body(...)) -> Dict:
    list_id = data.get("list_id")
    ingredients: List[str] = data.get("ingredients", [])
    if list_id in shopping_lists:
        shopping_lists[list_id].extend(ingredients)
        return {"success": True}
    return {"success": False}


@app.get("/get_shopping_list/{list_id}")
def get_shopping_list(list_id: str) -> Dict:
    return {"ingredients": shopping_lists.get(list_id, [])}
