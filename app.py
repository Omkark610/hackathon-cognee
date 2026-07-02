from flask import Flask, render_template, request, jsonify
import asyncio
import random
import json
import cognee

app = Flask(__name__)

#Questions Array
DEFAULT_ANIMALS = [
    {
        "name": "Lion",
        "description": "I am called the king of the jungle."
    },
    {
        "name": "Tiger",
        "description": "I have orange fur with black stripes."
    },
    {
        "name": "Elephant",
        "description": "I have a long trunk and huge ears."
    },
    {
        "name": "Giraffe",
        "description": "I am the tallest land animal."
    },
    {
        "name": "Zebra",
        "description": "I look like a horse with black and white stripes."
    },
    {
        "name": "Panda",
        "description": "I love eating bamboo."
    },
    {
        "name": "Monkey",
        "description": "I love climbing trees."
    },
    {
        "name": "Rabbit",
        "description": "I have long ears and love carrots."
    }
]


async def store_animals():
    """Store each animal in Cognee."""

    await cognee.forget(everything=True)

    for animal in DEFAULT_ANIMALS:
        await cognee.remember(
            f"""
Animal Name: {animal['name']}
Description: {animal['description']}
"""
        )


async def load_animals():
    """Retrieve animal list from Cognee."""

    try:
        result = await cognee.recall(
            "List every animal as JSON with name and description."
        )

        print(result)

        text = str(result)

        start = text.find("[")
        end = text.rfind("]") + 1

        if start != -1 and end != -1:
            return json.loads(text[start:end])

    except Exception as e:
        print(e)

    return DEFAULT_ANIMALS


@app.route("/")
def index():

    animal_list = asyncio.run(load_animals())

    target = random.choice(animal_list)

    options = random.sample(animal_list, 4)

    if target not in options:
        options[random.randint(0, 3)] = target

    random.shuffle(options)

    return render_template(
        "index.html",
        target=target,
        options=options
    )


@app.route("/check", methods=["POST"])
def check():

    data = request.get_json()

    if data["selected"] == data["answer"]:
        return jsonify({
            "correct": True,
            "message": "✅ Correct!"
        })

    return jsonify({
        "correct": False,
        "message": f"❌ Wrong! Correct answer: {data['answer']}"
    })


if __name__ == "__main__":

    asyncio.run(store_animals())

    app.run(debug=True)