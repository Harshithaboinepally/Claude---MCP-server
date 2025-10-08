import sys, logging, requests
from mcp.server.fastmcp import FastMCP

# Logging setup: always log to stderr (never stdout)
logging.basicConfig(
    stream=sys.stderr,
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("mcp.meals")

BASE_URL = "https://www.themealdb.com/api/json/v1/1"

# Initialize MCP server
mcp = FastMCP("meals")

# ------------------- Tools -------------------

@mcp.tool()
def search_meals_by_name(query: str, limit: int = 5):
    """Search for meals by name."""
    url = f"{BASE_URL}/search.php?s={query}"
    try:
        resp = requests.get(url).json()
    except Exception as e:
        log.error(f"API error: {e}")
        raise ValueError("Failed to reach TheMealDB API.")

    if not resp["meals"]:
        return {"message": "no matches", "results": []}

    results = []
    for meal in resp["meals"][:limit]:
        results.append({
            "id": meal["idMeal"],
            "name": meal["strMeal"],
            "area": meal["strArea"],
            "category": meal["strCategory"],
            "thumb": meal["strMealThumb"]
        })
    return results


@mcp.tool()
def meals_by_ingredient(ingredient: str, limit: int = 12):
    """List meals that use a given ingredient."""
    url = f"{BASE_URL}/filter.php?i={ingredient}"
    try:
        resp = requests.get(url).json()
    except Exception as e:
        log.error(f"API error: {e}")
        raise ValueError("Failed to reach TheMealDB API.")

    if not resp["meals"]:
        return {"message": "no matches", "results": []}

    results = []
    for meal in resp["meals"][:limit]:
        results.append({
            "id": meal["idMeal"],
            "name": meal["strMeal"],
            "thumb": meal["strMealThumb"]
        })
    return results


@mcp.tool()
def meal_details(id: str):
    """Get full details of a meal by ID."""
    url = f"{BASE_URL}/lookup.php?i={id}"
    try:
        resp = requests.get(url).json()
    except Exception as e:
        log.error(f"API error: {e}")
        raise ValueError("Failed to reach TheMealDB API.")

    if not resp["meals"]:
        return {"message": "meal not found"}

    meal = resp["meals"][0]

    # Collect ingredients
    ingredients = []
    for i in range(1, 21):
        ing = meal.get(f"strIngredient{i}")
        meas = meal.get(f"strMeasure{i}")
        if ing and ing.strip():
            ingredients.append({"name": ing, "measure": meas})

    return {
        "id": meal["idMeal"],
        "name": meal["strMeal"],
        "category": meal["strCategory"],
        "area": meal["strArea"],
        "instructions": meal["strInstructions"],
        "image": meal["strMealThumb"],
        "source": meal.get("strSource"),
        "youtube": meal.get("strYoutube"),
        "ingredients": ingredients
    }


@mcp.tool()
def random_meal():
    """Fetch a random meal."""
    url = f"{BASE_URL}/random.php"
    try:
        resp = requests.get(url).json()
    except Exception as e:
        log.error(f"API error: {e}")
        raise ValueError("Failed to reach TheMealDB API.")

    if not resp["meals"]:
        return {"message": "no random meal found"}

    meal = resp["meals"][0]

    ingredients = []
    for i in range(1, 21):
        ing = meal.get(f"strIngredient{i}")
        meas = meal.get(f"strMeasure{i}")
        if ing and ing.strip():
            ingredients.append({"name": ing, "measure": meas})

    return {
        "id": meal["idMeal"],
        "name": meal["strMeal"],
        "category": meal["strCategory"],
        "area": meal["strArea"],
        "instructions": meal["strInstructions"],
        "image": meal["strMealThumb"],
        "source": meal.get("strSource"),
        "youtube": meal.get("strYoutube"),
        "ingredients": ingredients
    }

# ------------------- Main -------------------

if __name__ == "__main__":
    log.info("Starting Meals MCP server...")
    mcp.run(transport="stdio")
