# AI-Tool-Calling — My First Tool-Using AI

A beginner project for the NexLevr Agentic AI Developer track (Quest 1).
It demonstrates **AI function calling**: a Gemini model decides on its own
to call a local Python function to look up a product's price, receives the
result, and then answers the user in natural language.

## What it does

The user asks a question like *"What is the price of a laptop?"*. The AI
does **not** know the prices itself — instead it calls a local Python
function `get_product_price()` that reads prices from `products.json`, and
then uses the returned value to answer.

## Project structure

    ```text
    AI-Tool-Calling/
    ├── main.py            # the script (tool definition + tool-use loop)
    ├── products.json      # local "database" of product prices
    ├── requirements.txt   # dependencies
    ├── .env               # holds the Gemini API key (NOT committed to GitHub)
    ├── .gitignore         # prevents .env from being uploaded
    └── README.md          # this file

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt

2. Create a .env file containing:

    ```text
    GEMINI_API_KEY=your_api_key_here

3. Run:

    ``` bash
    python main.py

# The tool-use loop, step by step
This is the core concept of the project. The model runs in a loop:

1. The user asks a question — e.g. "What is the price of a laptop?"

2. The tool is described to the model — we pass a tool schema
(get_price_tool) to the API. It tells the model that a function called
get_product_price exists, what it does, and what argument it needs
(product_name).

3. The model decides to call the tool — instead of answering directly,
the response contains a function_call part:
get_product_price({"product_name": "laptop"}).

4. Our code executes the real Python function — get_product_price()
reads products.json and returns a string such as
"The price of laptop is ₹55000".

5. The result is sent back to the model — we append the model's original
response (which carries its thought_signature, required by Gemini 3
models) and a function_response part containing the tool's output.

6. The model produces the final answer — it reads the tool result and
replies naturally, e.g. "The laptop costs ₹55,000."

If the model decides no tool is needed, it simply answers directly — the
else branch in ask_ai() handles that case.

# Example output

    👤 User: What is the price of a laptop?
    🤖 AI decided to call: get_product_price({'product_name': 'laptop'})
    🔧 Tool returned: The price of laptop is ₹55000
    🤖 AI final answer: The price of a laptop is ₹55,000.

    👤 User: What is the price of a car?
    🤖 AI decided to call: get_product_price({'product_name': 'car'})
    🔧 Tool returned: Sorry, I don't have a price for 'car'.
    🤖 AI final answer: I'm sorry, but I couldn't find a price for a car in our store.

# Notes / lessons learned
1. gemini-2.0-flash is retired and returns 404; this project uses
gemini-3.5-flash-lite, which is stable on the free tier.

2. Gemini 3 models require the thought_signature to be preserved: the
original model response must be passed back to the API unchanged, not
reconstructed by hand. Passing response.candidates[0].content does this
automatically.

3. The API key lives in .env and is excluded from Git via .gitignore.

# Author
Adeeba Tasneem — NexLevr Agentic AI Developer, Beginner track, Quest 1.

