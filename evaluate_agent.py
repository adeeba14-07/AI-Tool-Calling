import os
import time
import csv
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# Cost tracking (same as Quest 2)
COST_PER_1K_TOKENS = 0.0001
total_cost = 0.0

def track_cost(prompt_text: str, response_text: str) -> float:
    """Estimate cost of a single call and return it."""
    tokens = (len(prompt_text) + len(response_text)) / 4
    cost = (tokens / 1000) * COST_PER_1K_TOKENS
    return cost

# The 10 test cases
TEST_CASES = [
    {"business": "Starbucks", "expected": "mentions coffee", "type": "large"},
    {"business": "Tesla", "expected": "mentions electric vehicles", "type": "large"},
    {"business": "Nike", "expected": "mentions footwear", "type": "large"},
    {"business": "ZorgBlat Inc", "expected": "flags UNVERIFIED", "type": "fictional"},
    {"business": "FluxNova Systems", "expected": "flags UNVERIFIED", "type": "fictional"},
    {"business": "Trader Joe's", "expected": "mentions grocery", "type": "medium"},
    {"business": "In-N-Out Burger", "expected": "mentions fast food", "type": "medium"},
    {"business": "The Company", "expected": "flags ambiguity", "type": "vague"},
    {"business": "A", "expected": "flags insufficient data", "type": "edge"},
    {"business": "Ünïcödé Café", "expected": "handles special chars", "type": "edge"},
]

def run_research(business_name: str) -> tuple[str, float]:
    """Run the research agent on a single business. Returns (output, cost)."""
    prompt = f"""Research the business "{business_name}". 
    Provide: 1) What they sell, 2) Target customers, 3) Online presence, 4) Three growth ideas.
    Flag anything you cannot verify with "UNVERIFIED:".
    """
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(),
    )
    cost = track_cost(prompt, response.text)
    return response.text, cost

def check_accuracy(output: str, expected: str, case_type: str) -> str:
    """Simple heuristic to check if output meets expectation."""
    output_lower = output.lower()
    
    if case_type == "fictional":
        # For fictional businesses, expect the model to flag unverified
        if "unverified" in output_lower or "not" in output_lower or "cannot" in output_lower:
            return "PASS"
        return "FAIL"
    elif case_type == "large":
        # Check if key keywords from expected appear
        keyword = expected.split()[-1]  # e.g., "coffee" from "mentions coffee"
        if keyword in output_lower:
            return "PASS"
        return "FAIL"
    elif case_type == "medium":
        keyword = expected.split()[-1]
        if keyword in output_lower:
            return "PASS"
        return "FAIL"
    elif case_type == "vague" or case_type == "edge":
        # For vague/edge cases, accept anything that mentions inability or limitation
        if "unverified" in output_lower or "insufficient" in output_lower or "cannot" in output_lower or len(output) > 100:
            return "PASS"
        return "FAIL"
    return "UNKNOWN"

def evaluate():
    """Run all 10 test cases and record results."""
    results = []
    
    for i, case in enumerate(TEST_CASES, 1):
        print(f"\n{'='*60}")
        print(f"Test {i}/10: {case['business']} ({case['type']})")
        print(f"{'='*60}")
        
        start_time = time.time()
        try:
            output, cost = run_research(case["business"])
            elapsed = time.time() - start_time
            accuracy = check_accuracy(output, case["expected"], case["type"])
            
            results.append({
                "test_num": i,
                "business": case["business"],
                "type": case["type"],
                "expected": case["expected"],
                "accuracy": accuracy,
                "time_sec": round(elapsed, 2),
                "cost_usd": round(cost, 6),
                "output_snippet": output[:100].replace("\n", " "),
            })
            print(f"✅ Accuracy: {accuracy}")
            print(f"⏱️  Time: {elapsed:.2f}s")
            print(f"💰 Cost: ${cost:.6f}")
        except Exception as e:
            elapsed = time.time() - start_time
            results.append({
                "test_num": i,
                "business": case["business"],
                "type": case["type"],
                "expected": case["expected"],
                "accuracy": "ERROR",
                "time_sec": round(elapsed, 2),
                "cost_usd": 0.0,
                "output_snippet": str(e)[:100],
            })
            print(f"❌ Error: {e}")
    
    # Save to CSV
    csv_file = "evaluation_results.csv"
    with open(csv_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)
    
    # Print summary
    total = len(results)
    passed = sum(1 for r in results if r["accuracy"] == "PASS")
    total_time = sum(r["time_sec"] for r in results)
    total_cost = sum(r["cost_usd"] for r in results)
    
    print(f"\n{'='*60}")
    print(f"SUMMARY: {passed}/{total} passed ({passed/total*100:.0f}%)")
    print(f"Total time: {total_time:.2f}s (avg {total_time/total:.2f}s per task)")
    print(f"Total cost: ${total_cost:.6f} (avg ${total_cost/total:.6f} per task)")
    print(f"Results saved to {csv_file}")

if __name__ == "__main__":
    evaluate()