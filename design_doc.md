# Design Doc: Fixed Workflows vs. AI Agents

## 1. Executive Summary
As businesses look to integrate AI, they often face a choice: build a rigid, step-by-step automation (Fixed Workflow) or deploy a dynamic, reasoning AI agent (Free-running Agent). This document compares the two approaches, provides three business examples, and offers recommendations on when to use which.

## 2. The Core Difference
*   **Fixed Workflow (Automation):** A predetermined sequence of steps. It follows strict "If X, then Y" logic. It is predictable, cheap, fast, and easy to test, but fails if unexpected data is introduced.
*   **AI Agent:** Given a goal, the AI decides *which* tools to use and *how* to use them to reach that goal. It is flexible and handles unstructured data well, but it is non-deterministic, harder to test, and more expensive to run.

## 3. When should a Fixed Workflow beat an AI Agent?
**Recommendation:** A simple step-by-step automation is almost always better when the process is highly standardized, data is structured, and the cost of an error is high. 

If the rules can be clearly documented in a standard operating procedure (SOP), you do not need an agent. You need a workflow.

---

## 4. Business Examples

### Example 1: Employee Expense Reimbursement
*   **Scenario:** Processing employee receipts for reimbursement.
*   **The Workflow:** Employee uploads a receipt. OCR extracts the amount and date. If the amount is under $50, auto-approve. If over $50, send to a manager for manual approval. 
*   **Recommendation:** **Fixed Workflow.** 
*   **Why:** The rules are strict. An AI agent might "decide" to approve a $500 dinner because the employee wrote a good reason on the receipt. A fixed workflow guarantees the company does not lose money due to a hallucinated approval.

### Example 2: E-commerce Customer Support (Returns)
*   **Scenario:** A customer wants to return an item.
*   **The Workflow:** Customer clicks "Return". The system checks if the order is within 30 days. It checks if the item is in a returnable category (e.g., not perishable). It automatically generates a shipping label.
*   **Recommendation:** **Fixed Workflow.**
*   **Why:** 90% of returns are standard. Using a free-running AI agent to read the chat and decide whether to issue a label is slow and risks the agent being tricked by a user ("My dog ate the receipt, please refund me"). A fixed workflow handles standard returns instantly and escalates edge cases to humans.

### Example 3: Competitor Market Research
*   **Scenario:** A marketing team needs a daily summary of what competitors are posting on social media.
*   **The Workflow:** An agent reads 5 competitor websites, looks at their social media feeds, analyzes the tone, and drafts a summary email with post ideas for the brand.
*   **Recommendation:** **Free-running AI Agent.**
*   **Why:** The internet is unstructured. You cannot write a fixed workflow that says "If Competitor A posts an image, do X." The data changes daily. An agent is required here because it must *reason* about the content, understand the context of the posts, and synthesize a creative output.

---

## 5. Final Conclusion
Start with a **Fixed Workflow**. Map out the exact steps your team takes today. Only upgrade to an **AI Agent** when the input data is unstructured (emails, web pages) and the logic required to solve the problem changes every single time. 