import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# ============================================================
# GUARDRAIL 1: ALLOWED-TOOL LIST
# ============================================================
ALLOWED_TOOLS = {"research_business", "verify_brief", "publish_brief"}

def check_tool_allowed(tool_name: str) -> bool:
    """Reject any tool not in the whitelist."""
    if tool_name not in ALLOWED_TOOLS:
        print(f"🚫 GUARDRAIL: Tool '{tool_name}' is NOT allowed. Blocked.")
        return False
    print(f"✅ Tool '{tool_name}' is allowed.")
    return True

# ============================================================
# GUARDRAIL 2: COST CAP
# ============================================================
MAX_COST_USD = 0.05  # 5 cents cap for demo
total_cost_usd = 0.0
COST_PER_1K_TOKENS = 0.0001  # rough estimate for flash-lite

def track_cost(prompt_text: str, response_text: str) -> bool:
    """Estimate cost and halt if cap exceeded."""
    global total_cost_usd
    # Rough token estimate: ~4 chars per token
    tokens = (len(prompt_text) + len(response_text)) / 4
    cost = (tokens / 1000) * COST_PER_1K_TOKENS
    total_cost_usd += cost
    print(f"💰 Estimated cost this step: ${cost:.6f} | Total: ${total_cost_usd:.6f}")
    if total_cost_usd > MAX_COST_USD:
        print(f"🚫 GUARDRAIL: Cost cap of ${MAX_COST_USD} exceeded. Halting.")
        return False
    return True

# ============================================================
# GUARDRAIL 3: STEP LIMIT
# ============================================================
MAX_STEPS = 3
step_count = 0

def check_step_limit() -> bool:
    """Increment step counter and halt if exceeded."""
    global step_count
    step_count += 1
    print(f"📊 Step {step_count}/{MAX_STEPS}")
    if step_count > MAX_STEPS:
        print(f"🚫 GUARDRAIL: Step limit of {MAX_STEPS} reached. Halting.")
        return False
    return True

# ============================================================
# GUARDRAIL 4: HUMAN APPROVAL
# ============================================================
def require_human_approval(content: str, action: str) -> bool:
    """Pause and ask a human before irreversible action."""
    print("\n" + "="*50)
    print(f"⚠️  HUMAN APPROVAL REQUIRED: About to {action}")
    print("="*50)
    print(f"\nContent to be published:\n{content[:500]}...")
    print("\n" + "="*50)
    response = input("Type 'yes' to approve, anything else to reject: ").strip().lower()
    if response == "yes":
        print("✅ Human approved. Proceeding.")
        return True
    else:
        print("🚫 GUARDRAIL: Human rejected. Action aborted.")
        return False

# ============================================================
# TOOL FUNCTIONS (now guarded)
# ============================================================
def research_business(business_name: str) -> str:
    """Research a business using the model."""
    prompt = f"""Research the business "{business_name}". 
    Provide: 1) What they sell, 2) Target customers, 3) Online presence, 4) Three growth ideas.
    Flag anything you cannot verify with "UNVERIFIED:".
    """
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(),
    )
    if not track_cost(prompt, response.text):
        return "HALTED: Cost cap exceeded."
    return response.text

def verify_brief(draft: str) -> str:
    """Verify claims and flag unverified points."""
    prompt = f"""Review this brief and flag any unverified claims:
    {draft}
    Output a list of "⚠️ UNVERIFIED:" points.
    """
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
    )
    if not track_cost(prompt, response.text):
        return "HALTED: Cost cap exceeded."
    return response.text

def publish_brief(business_name: str, brief: str) -> None:
    """Simulate publishing the brief (guarded by human approval)."""
    if not require_human_approval(brief, f"publish brief for {business_name}"):
        print("❌ Publish cancelled by human.")
        return
    # Simulate publish
    print(f"\n📤 PUBLISHED: Brief for {business_name} has been sent to the CMS.")
    # In a real agent, this would be an API call, email, or social media post

# ============================================================
# MAIN AGENT LOOP (with all guardrails)
# ============================================================
def run_guarded_agent(business_name: str):
    """Run the research agent with all four guardrails active."""
    global step_count, total_cost_usd
    step_count = 0
    total_cost_usd = 0.0
    
    print("\n" + "🔒"*20)
    print("GUARDED RESEARCH AGENT")
    print("🔒"*20)
    
    # Step 1: Research (with step limit and tool check)
    if not check_step_limit():
        return
    if not check_tool_allowed("research_business"):
        return
    
    print(f"\n🔍 Researching: {business_name}...")
    draft = research_business(business_name)
    if draft.startswith("HALTED"):
        return
    
    # Step 2: Verify (with step limit and tool check)
    if not check_step_limit():
        return
    if not check_tool_allowed("verify_brief"):
        return
    
    print("\n🔎 Verifying claims...")
    verification = verify_brief(draft)
    if verification.startswith("HALTED"):
        return
    
    final_brief = f"# Business Brief: {business_name}\n\n{draft}\n\n## Verification\n{verification}"
    
    # Step 3: Publish (with step limit, tool check, and HUMAN APPROVAL)
    if not check_step_limit():
        return
    if not check_tool_allowed("publish_brief"):
        return
    
    print("\n📝 Preparing to publish...")
    publish_brief(business_name, final_brief)
    
    # Demo: Show guardrail status
    print("\n" + "="*50)
    print("GUARDRAIL DEMO COMPLETE")
    print("="*50)
    print(f"Steps used: {step_count}/{MAX_STEPS}")
    print(f"Cost incurred: ${total_cost_usd:.6f} (cap: ${MAX_COST_USD})")
    print(f"Tools allowed: {ALLOWED_TOOLS}")
    print("Human approval: required for publish step")

if __name__ == "__main__":
    business = input("Enter a business name to research: ").strip()
    if business:
        run_guarded_agent(business)