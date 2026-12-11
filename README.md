QUICKBOOK

Many people, especially college students, have ingredients at home but struggle to decide what to cook with them. QuickCook is a recipe recommender for that problem. You enter the ingredients you have and the program ranks recipes by how many of their ingredients you already have and how quickly they can be made. When a recipe needs something you don't have, it suggests a substitution.

The system uses a BAG OF WORDS model and is written in plain Python 3, using only the standard library.

---------------------------------

HOW TO USE 

quickcook.py : The recommender and its interactive command-line prototype 
evaluate.py : Evaluation script: retrieval precision and ranking quality 
recipes.csv : A sample dataset of 30 recipes |
README.md : This documentation |

Run : 

"python3 quickcook.py"

1. Type the ingredients you have, separated by commas, and press Enter.
2. QuickCook shows the top 5 recipes. For each one you see its score, its cooking time, how many of its ingredients you have, what you're missing, and any substitution tips.
3. Type a result's number to see its full details: an ingredient checklist ("[x] means you have it) and the cooking steps. Press Enter instead to search again.
4. Type "quit" to exit.


-------------------------------

INGRIDENT TIPS : 

1. Capitalization and plurals don't matter (Eggs = eggs = egg).

2. General ingredients match specific ones (chicken = chicken breast).

3, NO NEED FOR SALT PEPPER AND WATER. They are included automatically. 

---------------------------------------------

RUNNING THE EVALUATION :


Run on terminal  : python3 evaluate.py

The script runs six test ingredient lists. For each one, it prints the top 3 results, the Precision@3 and the ranking check described in EVALUATION below. At the end it prints a summary, for example:

Mean Precision@3: 0.72
Ranking consistency: 100.00% of pairs correctly ordered

---------------------------------------------

HOW THE SOFTWARE IS IMPLEMENTED

OVERVIEW : 


recipes.csv --> load_recipes() --> build_vocabulary() --> vocabulary {ingredient: index}
                                                               │
user input --> normalize() ──► to_bow_vector() ─┐              │
                                                ├--> recommend() --> ranked results  ---> print_results()
recipe ingredients --> to_bow_vector() ─────────┘                                     show_details()

------------------------------------------------

SOME OF THE STARATGIES USED :

1. Standardizes ingredient names by:
      Converting text to lowercase.
      Removing extra spaces.
      Converting simple plurals to singular words (tomatoes → tomato, eggs → egg).  Keeping words ending in -ss unchanged (like "swiss").


2. Loading the Data 
      Reads the CSV file using Python's csv.DictReader.
      Supports both Python lists and separator-based ingredient and step lists.
      Stores each recipe as a dictionary containing its name, cooking time, ingredients, and steps.

3. Bag-of-Words Model
      Vocabulary (build_vocabulary)
      Creates a list of all unique ingredients in the dataset.
      Assigns each ingredient an index.
      The sample dataset contains 56 unique ingredients.
      Vectors (to_bow_vector)
      Converts ingredient lists into numerical vectors.
      Each position represents how many times an ingredient appears.
      Ingredients such as olive oil are treated as a single term.
      Ingredient Expansion (expand_user_ingredients)
      Matches general ingredients to more specific ingredients (chicken → chicken breast).
      Automatically includes common pantry items.
      Builds the user's vector using the expanded ingredient list.
      Cosine similarity is used to compare the two vectors:

      cos(u, r) = (u · r) / (‖u‖ × ‖r‖)

      The result ranges from 0 (no ingredients in common) to 1 (identical ingredient lists).
      The program ranks recipes using the following steps:
      Separates ingredients into available and missing ingredients.
      Skips recipes with no matching ingredients.

      Calculates three scores between 0 and 1:

      Coverage: Percentage of main ingredients the user has, excluding pantry items.

      Cosine Similarity: Measures how closely the user's ingredients match the recipe.

      Speed: Gives higher scores to recipes with shorter cooking times.

      Calculates the final score:

      score = 0.6 × coverage + 0.2 × cosine + 0.2 × speed

      Coverage has the highest weight to prioritize recipes that require fewer additional ingredients.
      Sorts recipes by score and returns the top 5 by default.

-------------------------------------------------

SUBSITUTIONS :

Uses the SUBSTITUTIONS dictionary to suggest replacements for missing ingredients.
For example, butter can be replaced with olive oil or vegetable oil.
More substitutions can be added to the dictionary.

USER INTERFACE :

Collects ingredients from the user.
Calls recommend to find matching recipes.
Displays the ranked recipes.
Allows the user to select a recipe and view its details.

---------------------------------------------------

EVALUATION

evaluate.py measures two things:

1. Retrieval quality (Precision@3): Measures how many of the top 3 recommended recipes are relevant.

2.Ranking quality (Ordering Consistency): Checks whether the top 10 recipes are ranked correctly. A recipe should not rank lower if it has both better ingredient coverage and a shorter cooking time.


Results on the sample dataset:

| Metric | Result |
|---|---|
| Mean Precision@3 | 0.72 |
| Ranking consistency | 100% |



LIMITS AND POTENTIAL FOR IMPROVEMENT:

1. Matching only works in one direction. Allow matching in both directions.

2. Plural handling: Irregular plurals and spelling variations are not supported. Improve word processing.

3. Ingredient importance: All ingredients have equal importance. Use TF-IDF to give more weight to important ingredients.

4. Substitutions: Uses a small, manually created substitution list. Expand the list.

5. Cooking time vs. accuracy: Faster recipes can rank higher than recipes with better ingredient matches. Adjust the scoring weights to improve results.

-----------------------------------------


AI Disclosers:

AI Assistant : 
Helped debug the  Bag-of-Words model,  and the the ranking, 
Helped make the first version of the method to measure Precision@3 and whether the ranking order makes sense
Draft the README.md file
Wrote the sample recipes and substitution
Reviewed final code


My role:
wrote the project idea, proposal and goals.
Chose the problem and defined the requirements
tested the program on my own
Made edits to the files .
Writing code with help from AI 
Found Problems and errors and helped fix with AI

