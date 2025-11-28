from flask import Flask, render_template, request
import json, random

app = Flask(__name__)

# Load destinations from JSON
with open("destinations.json", "r") as f:
    destinations = json.load(f)

# Extract unique options
budgets = sorted(list({dest["budget"].lower() for dest in destinations}))
travel_types = sorted(list({dest["travel_type"].lower() for dest in destinations}))
categories = sorted(list({dest["category"].lower() for dest in destinations}))

# Function to check if any word in user_emotion matches destination emotions
def emotion_match(dest_emotions, user_emotion):
    dest_emotions_lower = [e.lower() for e in dest_emotions]
    user_words = [w.strip() for w in user_emotion.lower().split()]
    # Return True if any word in user_emotion matches any destination emotion
    return any(word in dest_emotions_lower for word in user_words)

def recommend_destination(emotion, budget, travel_type, category):
    emotion = emotion.strip().lower()
    budget = budget.strip().lower()
    travel_type = travel_type.strip().lower()
    category = category.strip().lower()

    def matches(d, check_budget=True, check_travel=True, check_category=True):
        return (
            emotion_match(d["emotions"], emotion) and
            (d["budget"].lower() == budget if check_budget else True) and
            (d["travel_type"].lower() == travel_type if check_travel else True) and
            (d["category"].lower() == category if check_category else True)
        )

    # 1️⃣ Exact match (all filters)
    results = [d for d in destinations if matches(d)]
    
    # 2️⃣ Relax category
    if not results:
        results = [d for d in destinations if matches(d, check_category=False)]
    
    # 3️⃣ Relax travel type + category
    if not results:
        results = [d for d in destinations if matches(d, check_travel=False, check_category=False)]
    
    # 4️⃣ Relax budget + travel type + category
    if not results:
        results = [d for d in destinations if matches(d, check_budget=False, check_travel=False, check_category=False)]
    
    # 5️⃣ Fallback – return all destinations matching any emotion word
    if not results:
        results = [d for d in destinations if emotion_match(d["emotions"], emotion)]
    
    # 6️⃣ Final fallback – random destination if still empty
    if not results:
        results = [random.choice(destinations)]
    
    return results

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        emotion = request.form.get("emotion") or ""
        budget = request.form.get("budget") or ""
        travel_type = request.form.get("travel_type") or ""
        category = request.form.get("destination_type") or ""

        results = recommend_destination(emotion, budget, travel_type, category)

        return render_template(
            "index.html",
            recommendations=results,
            budgets=budgets,
            travel_types=travel_types,
            categories=categories
        )

    return render_template(
        "index.html",
        recommendations=None,
        budgets=budgets,
        travel_types=travel_types,
        categories=categories
    )

if __name__ == "__main__":
    app.run(debug=True)
