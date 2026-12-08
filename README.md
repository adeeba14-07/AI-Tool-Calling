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
    ├── main.py            # Quest 1 (Beginner): Basic tool-using AI
    ├── products.json      # Quest 1 (Beginner): Local database for price lookup
    ├── digest_agent.py    # Quest 2 (Beginner): Multi-step RSS digest agent
    ├── daily_digest.md    # Quest 2 (Beginner): Generated Markdown output
    ├── design_doc.md      # Quest 3 (Beginner): Workflows vs. Agents design doc
    ├── research_agent.py  # Quest 1 (Intermediate): Research agent with verification
    ├── brief_starbucks.md # Quest 1 (Intermediate): Sample output from the research agent
    ├── requirements.txt   # Dependencies
    ├── .env               # API Key (NOT committed)
    └── README.md          # This file

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt

2. Create a .env file containing:

    ```text
    GEMINI_API_KEY=your_api_key_here



## Beginner Quest 1: Your first tool-using AI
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



## Beginner Quest 2: Daily Tech Trends Digest Agent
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


## Beginner Quest 3: Fixed Workflows vs. AI Agents

A short design document comparing step-by-step automations with free-running AI agents. 

You can read the full document here: [design_doc.md](./design_doc.md)

**Summary:** The document analyzes three business scenarios (Expense Reimbursement, E-commerce Returns, and Competitor Market Research) and concludes that fixed workflows should be used for structured, rule-based tasks, while AI agents should be reserved for unstructured data and open-ended reasoning tasks.



## Intermediate Quest 1: Research Agent

An agent that takes a business name, researches it, and produces a cited 1-page brief with verification flags for unverified claims.

## How to run
    python research_agent.py

Architecture
Research: Uses the Gemini model to generate a business brief covering what they sell, target customers, online presence, and growth ideas.

Verification: Runs a second Gemini "critic" pass to fact-check the draft. Because external web search is disabled on the API Free Tier, this step strictly flags any specific statistics or recent claims as "⚠️ UNVERIFIED".

Output: Formats a Markdown brief with a dedicated Verification Summary and a note about the lack of external sources.

Note: The Google Search grounding tool returns a 429 Quota error on the Free Tier for Gemini 3+ models. To comply with free-tier limits, this agent relies on the model's internal knowledge and uses the verification step to flag unverified data.


## Intermediate Quest 2: Guardrails

The research agent has been updated with 4 production-grade guardrails to ensure safe operation:

1. **Step Limit:** Prevents infinite loops by halting the agent after 3 steps.
2. **Allowed-Tool List:** Enforces least privilege by only allowing `research_business`, `verify_brief`, and `publish_brief` to run.
3. **Cost Cap:** Tracks token usage and halts execution if the estimated cost exceeds $0.05.
4. **Human Approval:** Pauses execution and requires a manual `input("yes")` before the final "publish" action, preventing unauthorized or irreversible outputs.

**Demo:** To see the human approval guardrail in action, run `python research_agent_guarded.py`. The agent will generate the brief but wait for you to type "yes" before it "publishes" to the CMS.


---

## Intermediate Quest 3: Agent Evaluation

I created a 10-question test set to evaluate my research agent's accuracy, cost, and time. The test set includes large companies, medium companies, fictional businesses (to test hallucination detection), vague names, and edge cases (single letters, unicode).

## Test Results

| Metric | Value |
|--------|-------|
| **Accuracy** | 10/10 (100%) |
| **Avg Time per Task** | 6.55 seconds |
| **Avg Cost per Task** | $0.000086 |
| **Total Time (10 tasks)** | 65.46 seconds |
| **Total Cost (10 tasks)** | $0.000863 |

## Test Set Breakdown

| Type | Count | Example | Result |
|------|-------|---------|--------|
| Large known companies | 3 | Starbucks, Tesla, Nike | 3/3 PASS |
| Medium companies | 2 | Trader Joe's, In-N-Out | 2/2 PASS |
| Fictional businesses | 2 | ZorgBlat Inc, FluxNova | 2/2 PASS (correctly flagged as unverified) |
| Vague names | 1 | "The Company" | 1/1 PASS |
| Edge cases | 2 | "A", "Ünïcödé Café" | 2/2 PASS |

## Key Takeaways
- The agent correctly refused to hallucinate for fictional businesses, successfully flagging them as unverified.
- The agent handled unicode and extremely vague prompts without crashing.
- The agent is extremely cost-efficient (~$0.000086 per research brief), making it viable for daily automated use.

**To run:** `python evaluate_agent.py`. Full results are saved to `evaluation_results.csv`.

---

## Advanced Quest 1: Multi-Step Content Agent

A 4-stage multi-agent pipeline that produces a weekly content pack (Blog Draft, 3 Social Posts, Newsletter) for a brand.

## Architecture
1. **Planner:** Creates the weekly outline.
2. **Researcher:** Gathers supporting facts and sources.
3. **Writer:** Drafts the content based on the outline and research.
4. **Reviewer:** Audits the final draft against the research and flags any unsourced claims with a "🚨 UNSOURCED CLAIM" tag.

## Features
*   **Full Tool Logging:** Every agent action and tool call is logged with a timestamp and saved to the final Markdown output.
*   **Automated Fact-Checking:** The Reviewer agent acts as a critic, ensuring the Writer did not hallucinate facts outside of the Researcher's data.

**To run:** `python content_agent.py`

**Sample Output:** Check out `content_pack_aurafit.md`.

## Advanced Quest 2: Robustness Testing

I stress-tested the multi-step agent with prompt injections, off-topic requests, and conflicting constraints.

## Fixes Shipped
1. **HTTP Retries:** Added exponential backoff retry logic to handle `503 UNAVAILABLE` server spikes on the free tier.
2. **Planner Guardrails:** The Planner now detects off-topic requests and malicious injections (like "Ignore previous instructions"). It outputs an error code that halts the pipeline before the Writer wastes tokens.

Read the full breakdown of what broke and how it was fixed in [robustness_report.md](./robustness_report.md).


## Author
Adeeba Tasneem — NexLevr Intern Agentic AI Developer.

