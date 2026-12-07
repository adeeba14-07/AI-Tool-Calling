import json
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Load the API key from .env
load_dotenv()
client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY"),
    http_options=types.HttpOptions(
        retry_options=types.HttpRetryOptions(
            attempts=6,
            http_status_codes=[408, 429, 500, 502, 503, 504],
        ),
    ),
)

# ---------------------------------------------------------
# STEP 1: Define the local tool (the Python function)
# ---------------------------------------------------------
def get_product_price(product_name: str) -> str:
    """Look up a product's price from the local JSON file."""
    with open("products.json", "r") as f:
        products = json.load(f)
    
    product_name = product_name.lower().strip()
    if product_name in products:
        return f"The price of {product_name} is ₹{products[product_name]}"
    return f"Sorry, I don't have a price for '{product_name}'."

# ---------------------------------------------------------
# STEP 2: Describe the tool to the AI (schema)
# ---------------------------------------------------------
get_price_tool = types.Tool(
    function_declarations=[
        types.FunctionDeclaration(
            name="get_product_price",
            description="Look up the price of a product from the local store file.",
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "product_name": types.Schema(
                        type=types.Type.STRING,
                        description="The name of the product, e.g. 'laptop'"
                    )
                },
                required=["product_name"],
            ),
        )
    ]
)

# ---------------------------------------------------------
# STEP 3: The tool-use loop
# ---------------------------------------------------------
def ask_ai(question: str):
    print(f"\n👤 User: {question}")

    # Send the question + tool definitions to Gemini
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=question,
        config=types.GenerateContentConfig(tools=[get_price_tool]),
    )

    # STEP 3a: Detect if the AI wants to call a tool
    if response.function_calls:
        call = response.function_calls[0]
        print(f"🤖 AI decided to call: {call.name}({call.args})")

        # STEP 3b: Execute the actual Python function
        result = get_product_price(**call.args)
        print(f"🔧 Tool returned: {result}")

        # STEP 3c: Send the result back to the AI
        follow_up = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=[
            types.Content(role="user", parts=[types.Part(text=question)]),
            response.candidates[0].content,  # Key: use the original model response returned by the API, which automatically includes thought_signature
            types.Content(role="user", parts=[types.Part(
                function_response=types.FunctionResponse(
                    name=call.name,
                    response={"result": result}
                )
            )]),
        ],
        config=types.GenerateContentConfig(tools=[get_price_tool]),
        )
        print(f"🤖 AI final answer: {follow_up.text}")
    else:
        # STEP 3d: No tool needed
        print(f"🤖 AI (no tool): {response.text}")

# ---------------------------------------------------------
# STEP 4: Test it
# ---------------------------------------------------------
if __name__ == "__main__":
    ask_ai("What is the price of a laptop?")
    ask_ai("How much do headphones cost?")
    ask_ai("What is the price of a car?")