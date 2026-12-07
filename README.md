# AI-Tool-Calling — A Tool-Using AI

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

    AI-Tool-Calling/
    ├── main.py            # the script (tool definition + tool-use loop)
    ├── products.json      # local "database" of product prices
    ├── requirements.txt   # dependencies
    ├── digest_agent.py    # Quest 2: Multi-step RSS digest agent
    ├── daily_digest.md    # Quest 2: The generated Markdown output from the agent
    ├── design_doc.md      # Quest 3: Design doc comparing workflows vs. agents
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



## Quest 1: Your first tool-using AI
A beginner project demonstrating AI function calling. A Gemini model decides on its own to call a local Python function to look up a product's price, receives the result, and answers the user.

How to run:

    python main.py

## The tool-use loop, step by step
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

## Example output

    👤 User: What is the price of a laptop?
    🤖 AI decided to call: get_product_price({'product_name': 'laptop'})
    🔧 Tool returned: The price of laptop is ₹55000
    🤖 AI final answer: The price of a laptop is ₹55,000.

    👤 User: What is the price of a car?
    🤖 AI decided to call: get_product_price({'product_name': 'car'})
    🔧 Tool returned: Sorry, I don't have a price for 'car'.
    🤖 AI final answer: I'm sorry, but I couldn't find a price for a car in our store.

## Notes / lessons learned
1. gemini-2.0-flash is retired and returns 404; this project uses
gemini-3.5-flash-lite, which is stable on the free tier.

2. Gemini 3 models require the thought_signature to be preserved: the
original model response must be passed back to the API unchanged, not
reconstructed by hand. Passing response.candidates[0].content does this
automatically.

3. The API key lives in .env and is excluded from Git via .gitignore.



## Quest 2: Daily Tech Trends Digest Agent
A multi-step agent that fetches today's top news from 5 different Tech RSS feeds, uses the Gemini API to analyze them, and generates a daily 5-bullet digest with source links and creative social media post ideas.

## How to run
    
    python digest_agent.py

## Agent Architecture

Fetch: Uses the feedparser library to read 5 Tech RSS feeds (TechCrunch, The Verge, Ars Technica, Wired, and Hacker News) and collects the top 3 articles from each.

Synthesize: Packages the article titles, summaries, and links into a prompt and sends it to the Gemini model (gemini-3.5-flash-lite).

Output: The AI generates a beautifully formatted Markdown digest and saves it to daily_digest.md.

## Sample Output
You can view the full generated output in daily_digest.md, but here is a snippet:
  
      **The New York Times Acquires Letterboxd for $330M**  
      The New York Times is purchasing the popular film-tracking social platform Letterboxd for $330 million...
      [Read more](https://techcrunch.com/...)
      *Social Media Post Idea:* A poll asking followers: "What’s the first movie you're logging on Letterboxd under the new NYT era? 🍿 Drop your five-star masterpieces below!"

---


## Quest 3: Fixed Workflows vs. AI Agents

A short design document comparing step-by-step automations with free-running AI agents. 

You can read the full document here: [design_doc.md](./design_doc.md)

**Summary:** The document analyzes three business scenarios (Expense Reimbursement, E-commerce Returns, and Competitor Market Research) and concludes that fixed workflows should be used for structured, rule-based tasks, while AI agents should be reserved for unstructured data and open-ended reasoning tasks.


## Author
Adeeba Tasneem — NexLevr Agentic AI Developer, Beginner track, Quest 1.

