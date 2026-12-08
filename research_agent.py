import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# ---------------------------------------------------------
# STEP 1: Research the business (Using internal knowledge)
# ---------------------------------------------------------
def research_business(business_name: str) -> tuple[str, list[dict]]:
    """Gather information about the business using the model's internal knowledge."""
    prompt = f"""Research the business "{business_name}". 
    Provide information about:
    1. What they sell (products/services)
    2. Who their customers are (target audience)
    3. Their online presence (website, social media, reviews)
    4. Three potential growth ideas
    
    For each claim you make, state if it is based on general knowledge. 
    If you are unsure or the information might be outdated, explicitly state "UNVERIFIED: [what could not be found]".
    """
    
    # We removed the Google Search tool to avoid the 429 Quota Error on the Free Tier
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(),
    )
    
    # Since we don't have search grounding, citations will be empty
    citations = []
    
    return response.text, citations

# ---------------------------------------------------------
# STEP 2: Verify claims and flag unverified points
# ---------------------------------------------------------
def verify_brief(draft: str, citations: list[dict]) -> str:
    """Run a verification pass to flag claims not supported by sources."""
    
    citation_text = "No external web sources were provided because the Google Search tool is disabled on the Free Tier." if not citations else "Sources provided."
    
    prompt = f"""You are a strict fact-checker. Review this business brief.
    
    BRIEF:
    {draft}
    
    SOURCE STATUS:
    {citation_text}
    
    Your task:
    Because no external web links were used, you must flag any specific claims (like exact revenue numbers, recent dates, or specific statistics) as "⚠️ UNVERIFIED: [claim description]".
    If a claim is general common knowledge (e.g., 'Starbucks sells coffee'), you do not need to flag it.
    
    Output a bulleted list of the unverified points.
    """
    
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
    )
    return response.text

# ---------------------------------------------------------
# STEP 3: Format the final brief with citations
# ---------------------------------------------------------
def format_brief(business_name: str, draft: str, citations: list[dict], verification: str) -> str:
    """Format the final 1-page brief with citations and verification flags."""
    
    # Build citation reference list
    citation_refs = ""
    if citations:
        citation_refs = "\n\n## Sources\n" + "\n".join([
            f"[{c['index']}] [{c['title']}]({c['uri']})" 
            for c in citations
        ])
    else:
        citation_refs = "\n\n## Sources\n*No external web sources used (Free Tier limitation).*"
    
    brief = f"""# Business Brief: {business_name}

{draft}

## Verification Summary

{verification}
{citation_refs}
"""
    return brief

# ---------------------------------------------------------
# STEP 4: Run the agent
# ---------------------------------------------------------
if __name__ == "__main__":
    business = input("Enter a business name to research: ").strip()
    
    if not business:
        print("No business name provided. Exiting.")
        exit(1)
    
    print(f"\n🔍 Researching: {business}...")
    draft, citations = research_business(business)
    print(f"✅ Research complete.")
    
    print("\n🔎 Verifying claims and flagging unverified points...")
    verification = verify_brief(draft, citations)
    
    final_brief = format_brief(business, draft, citations, verification)
    
    # Print to terminal
    print("\n" + "="*60)
    print("GENERATED BRIEF")
    print("="*60 + "\n")
    print(final_brief)
    
    # Save to file
    filename = f"brief_{business.lower().replace(' ', '_')}.md"
    with open(filename, "w", encoding="utf-8") as f:
        f.write(final_brief)
    print(f"\n✅ Brief saved to '{filename}'")