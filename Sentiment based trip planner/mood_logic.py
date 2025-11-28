from textblob import TextBlob
import json
import random

def analyze_mood(text):
    blob = TextBlob(text)
    polarity = blob.sentiment.polarity

    if polarity > 0.5:
        return "excited"
    elif polarity > 0:
        return "happy"
    elif polarity == 0:
        return "tired"
    else:
        return "sad"

def get_destination(mood):
    with open('destinations.json', 'r') as f:
        data = json.load(f)
    return random.choice(data[mood])
