"""
   
To Use/Start the Program : 

Run:  python3 evaluate.py

"""

from quickcook import build_vocabulary, load_recipes, recommend

K = 3

# Each test: ingredients the user has -> recipes a person would call relevant.
TESTS = [
    (["egg", "butter", "milk"],
     {"Scrambled Eggs", "French Toast", "Cheese Omelette", "Pancakes"}),
    (["bread", "cheddar cheese", "butter"],
     {"Grilled Cheese Sandwich", "Cheese Omelette", "French Toast"}),
    (["rice", "egg", "soy sauce", "green onion"],
     {"Egg Fried Rice", "Fried Rice with Vegetables", "Ramen Upgrade"}),
    (["pasta", "garlic", "butter", "parmesan cheese"],
     {"Garlic Butter Pasta", "Spaghetti with Tomato Sauce", "Mac and Cheese"}),
    (["banana", "milk", "honey", "yogurt"],
     {"Banana Smoothie", "Overnight Oats", "Peanut Butter Banana Toast"}),
    (["chicken", "tortilla", "cheddar cheese"],
     {"Chicken Quesadilla", "Chicken Caesar Wrap", "Bean and Cheese Burrito", "Beef Tacos"}),
]


def precision_at_k(results, relevant, k):
    top = [r["recipe"]["name"] for r in results[:k]]

    return sum(1 for name in top if name in relevant) / k


def out_of_order_pairs(results):
   
    bad, total = 0, 0
    for i in range(len(results)):

        for j in range(i + 1, len(results)):

            a, b = results[i], results[j]
            total += 1
            if (b["coverage"] > a["coverage"]
                    and b["recipe"]["minutes"] < a["recipe"]["minutes"]):
                bad += 1
    return bad, total


def main():
    recipes = load_recipes("recipes.csv")

    vocab = build_vocabulary(recipes)

    precisions, bad_total, pair_total = [], 0, 0

    for ingredients, relevant in TESTS:
        results = recommend(ingredients, recipes, vocab, top_k=10)
        p = precision_at_k(results, relevant, K)
        bad, total = out_of_order_pairs(results)

        precisions.append(p)
        bad_total += bad

        pair_total += total

        print(f"Input: {', '.join(ingredients)}")
        for n, r in enumerate(results[:K], 1):
            tag = "relevant" if r["recipe"]["name"] in relevant else "-"
            print(f"  {n}. {r['recipe']['name']:<28} score={r['score']:<6} "
                  f"coverage={r['coverage']:.2f} time={r['recipe']['minutes']}m  {tag}")
        print(f"  Precision@{K}: {p:.2f}   out-of-order pairs: {bad}/{total}\n")

    print("=============================================================")
    print(f"Mean Precision@{K}: {sum(precisions) / len(precisions):.2f}")
    print(f"Ranking consistency: {1 - bad_total / pair_total:.2%} of pairs correctly ordered")


if __name__ == "__main__":
    main()
