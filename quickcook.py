

import ast
import csv
import math
import sys

# Ingredients we assume everyone has, so they never count as "missing".
PANTRY = {"salt", "pepper", "water"}

# Simple substitution suggestions for missing ingredients.
SUBSTITUTIONS = {
    "butter": "olive oil or vegetable oil",
    "milk": "water or plant milk",
    "heavy cream": "milk + butter",
    "sour cream": "plain yogurt",
    "yogurt": "sour cream",
    "egg": "1 tbsp ground flax + 3 tbsp water",
    "lemon juice": "vinegar or lime juice",
    "lime juice": "lemon juice",
    "brown sugar": "white sugar",
    "sugar": "honey",
    "honey": "sugar",
    "onion": "green onion or shallot",
    "garlic": "garlic powder",
    "parmesan cheese": "any hard cheese",
    "cheddar cheese": "any melting cheese",
    "rice": "quinoa or couscous",
    "pasta": "rice noodles",
    "soy sauce": "salt + a little vinegar",
    "chicken": "tofu or turkey",
    "ground beef": "ground turkey",
    "bread": "tortilla",
    "tortilla": "bread",
}

# Weights for the final score (they add up to 1).
W_COVERAGE = 0.6
W_COSINE = 0.2
W_SPEED = 0.2


# ---------------------------------------------------------------------------
# Text cleaning
# ---------------------------------------------------------------------------
def normalize(ingredient):
    """Lowercase, trim, and make a simple singular form ('eggs' -> 'egg')."""
    word = ingredient.strip().lower()
    if word.endswith("oes"):          # tomatoes -> tomato
        word = word[:-2]
    elif word.endswith("s") and not word.endswith("ss"):
        word = word[:-1]               # eggs -> egg
    return word


# ---------------------------------------------------------------------------
# Loading the dataset
# ---------------------------------------------------------------------------
def parse_list(text, sep):
    """Read a list stored either as "['a', 'b']" (Food.com style) or 'a;b'."""
    text = text.strip()
    if text.startswith("["):
        return ast.literal_eval(text)
    return [x for x in text.split(sep) if x.strip()]


def load_recipes(path):
    """Load recipes from a CSV with columns: name, minutes, ingredients, steps."""
    recipes = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            recipes.append({
                "name": row["name"].strip(),
                "minutes": int(float(row["minutes"])),
                "ingredients": [normalize(i) for i in parse_list(row["ingredients"], ";")],
                "steps": parse_list(row.get("steps", ""), "|"),
            })
    return recipes



# Bag-of-Words model

def build_vocabulary(recipes):
    """Every unique ingredient in the dataset gets an index (a column)."""
    vocab = sorted({ing for r in recipes for ing in r["ingredients"]})
    return {ing: i for i, ing in enumerate(vocab)}


def to_bow_vector(ingredients, vocab):
    """Turn a list of ingredients into a BoW count vector."""
    vector = [0] * len(vocab)
    for ing in ingredients:
        if ing in vocab:
            vector[vocab[ing]] += 1
    return vector


def cosine_similarity(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


# ---------------------------------------------------------------------------
# Matching and ranking
# ---------------------------------------------------------------------------
def user_has(recipe_ing, user_ings):
    """True if the user has this ingredient.
    'chicken' from the user also matches 'chicken breast' in a recipe."""
    if recipe_ing in PANTRY or recipe_ing in user_ings:
        return True
    words = recipe_ing.split()
    return any(u in words for u in user_ings)


def expand_user_ingredients(user_ings, vocab):
    """Map the user's words onto dataset ingredients so the BoW vectors line up
    (e.g. 'chicken' also turns on 'chicken breast')."""
    expanded = set(user_ings) | PANTRY
    for ing in vocab:
        if user_has(ing, user_ings):
            expanded.add(ing)
    return list(expanded)


def recommend(user_input, recipes, vocab, top_k=5):
    user_ings = {normalize(x) for x in user_input}
    user_vec = to_bow_vector(expand_user_ingredients(user_ings, vocab), vocab)

    results = []
    for r in recipes:
        have = [i for i in r["ingredients"] if user_has(i, user_ings)]
        missing = [i for i in r["ingredients"] if i not in have]
        if not have:
            continue

        # Pantry items (salt, pepper...) don't count, so they can't inflate the match.
        main_ings = [i for i in r["ingredients"] if i not in PANTRY] or r["ingredients"]
        coverage = sum(1 for i in main_ings if i in have) / len(main_ings)
        cosine = cosine_similarity(user_vec, to_bow_vector(r["ingredients"], vocab))
        speed = 1 / (1 + r["minutes"] / 30)   # 0 min -> 1.0, 30 min -> 0.5

        score = W_COVERAGE * coverage + W_COSINE * cosine + W_SPEED * speed
        results.append({
            "recipe": r,
            "score": round(score, 3),
            "coverage": coverage,
            "have": have,
            "missing": missing,
            "substitutions": {m: SUBSTITUTIONS[m] for m in missing if m in SUBSTITUTIONS},
        })

    results.sort(key=lambda x: x["score"], reverse=True)
    return results[:top_k]



# Display and the command line prototype

def print_results(results):
    if not results:
        print("No recipes found. Try adding more ingredients.\n")
        return
    for n, res in enumerate(results, 1):
        r = res["recipe"]
        print(f"{n}. {r['name']}  (score {res['score']}, {r['minutes']} min, "
              f"you have {len(res['have'])}/{len(r['ingredients'])} ingredients)")
        if res["missing"]:
            print(f"   Missing: {', '.join(res['missing'])}")
        for item, sub in res["substitutions"].items():
            print(f"   Tip: instead of {item}, try {sub}")
    print()


def show_details(result):
    r = result["recipe"]
    print(f"\n=== {r['name']} ({r['minutes']} minutes) ===")
    print("Ingredients:")
    for ing in r["ingredients"]:
        mark = "[x]" if ing in result["have"] else "[ ]"
        print(f"  {mark} {ing}")
    print("Steps:")
    for i, step in enumerate(r["steps"], 1):
        print(f"  {i}. {step.strip()}")
    print()


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "recipes.csv"
    recipes = load_recipes(path)
    vocab = build_vocabulary(recipes)
    print(f"QuickCook loaded {len(recipes)} recipes ({len(vocab)} unique ingredients).")

    while True:
        text = input("Enter your ingredients, comma separated (or 'quit'): ").strip()
        if text.lower() in ("quit", "q", "exit"):
            break
        results = recommend(text.split(","), recipes, vocab)
        print_results(results)

        choice = input("Type a number to see details, or press Enter to search again: ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(results):
            show_details(results[int(choice) - 1])


if __name__ == "__main__":
    main()
