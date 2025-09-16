from flask import Flask, request, render_template_string
import random, re
import nltk
from nltk.corpus import wordnet

# make sure these are downloaded at least once
nltk.download("wordnet")
nltk.download("omw-1.4")

app = Flask(__name__)

def get_synonym(word):
    synonyms = []
    for syn in wordnet.synsets(word):
        for lemma in syn.lemmas():
            synonym = lemma.name().replace("_", " ")
            if synonym.lower() != word.lower():
                synonyms.append(synonym)
    return random.choice(synonyms) if synonyms else word

def humanize_text(text, synonym_chance=0.3, restructure_chance=0.2):
    sentences = re.split(r'(?<=[.!?]) +', text)
    new_sentences = []

    for sentence in sentences:
        words = sentence.split()
        new_words = []
        for word in words:
            stripped = re.sub(r'[^\w\s]', '', word)
            if stripped.isalpha() and random.random() < synonym_chance:
                new_word = get_synonym(stripped)
                if word[0].isupper():
                    new_word = new_word.capitalize()
                if word[-1] in ",.!?":
                    new_word += word[-1]
                new_words.append(new_word)
            else:
                new_words.append(word)
        new_sentence = " ".join(new_words)
        new_sentences.append(new_sentence)

    return " ".join(new_sentences)

@app.route("/", methods=["GET", "POST"])
def index():
    result = ""
    if request.method == "POST":
        input_text = request.form["text"]
        result = humanize_text(input_text)
    return render_template_string("""
        <!DOCTYPE html>
            <html>
            <head>
            <title>AI Humanizer</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 40px; background: #f4f4f4; }
                textarea { width: 100%; height: 150px; margin-bottom: 10px; }
                button { padding: 10px 20px; background: #333; color: #fff; border: none; cursor: pointer; }
                .result { margin-top: 20px; padding: 15px; background: #fff; border: 1px solid #ccc; }
            </style>
        </head>
        <body>
            <h1>AI Humanizer</h1>
            <form method="post">
                <textarea name="text" placeholder="Paste text here..."></textarea><br>
                <button type="submit">Humanize</button>
            </form>
            {% if result %}
            <div class="result">
                <h3>Humanized Text:</h3>
                <p>{{ result }}</p>
            </div>
            {% endif %}
        </body>
        </html>
    """, result=result)

if __name__ == "__main__":
    app.run(debug=True)
