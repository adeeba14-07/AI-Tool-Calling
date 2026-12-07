import feedparser
import os
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Load the API key from .env
load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# 5 Tech RSS Feeds
FEEDS = [
    "https://techcrunch.com/feed/",
    "https://www.theverge.com/rss/index.xml",
    "https://feeds.arstechnica.com/arstechnica/index",
    "https://www.wired.com/feed/rss",
    "https://hnrss.org/frontpage"
]

def fetch_articles():
    """Fetch articles from all 5 RSS feeds."""
    articles = []
    print("Fetching articles from RSS feeds...")
    
    for url in FEEDS:
        try:
            # Parse the RSS feed
            parsed = feedparser.parse(url)
            
            # Grab the top 3 articles from each feed
            for entry in parsed.entries[:3]:
                # Clean up the summary (remove HTML tags simply by truncating)
                summary = entry.get("summary", "")
                if len(summary) > 300:
                    summary = summary[:300] + "..."
                    
                articles.append({
                    "title": entry.get("title", "No Title"),
                    "link": entry.get("link", ""),
                    "summary": summary
                })
            print(f"✅ Successfully fetched from: {url}")
        except Exception as e:
            print(f"❌ Failed to fetch from {url}. Error: {e}")
            
    print(f"Total articles collected: {len(articles)}\n")
    return articles

def create_digest(articles):
    """Send the collected articles to Gemini to create the digest."""
    print("Sending articles to Gemini to generate digest...")
    
    # Convert the list of articles to a JSON string for the prompt
    articles_text = json.dumps(articles, indent=2)
    
    prompt = f"""
    You are a content strategist for a tech brand. 
    Here are today's top articles from various tech news sources:
    
    {articles_text}
    
    Your task:
    Create a daily digest with exactly FIVE bullet points summarizing the most interesting and relevant stories from these articles.
    
    Requirements for each bullet point:
    1. A brief 1-2 sentence summary of the news.
    2. The source link (use Markdown format: [Read more](URL)).
    3. ONE creative social media post idea that a tech brand could use based on this news.
    
    Format the entire response in clean, beautiful Markdown. Add a title at the top: "# Daily Tech Trends Digest".
    """
    
    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.7, # A bit of creativity for the post ideas
            )
        )
        return response.text
    except Exception as e:
        print(f"Error generating digest: {e}")
        return None

if __name__ == "__main__":
    # 1. Fetch the news
    articles = fetch_articles()
    
    if articles:
        # 2. Generate the digest using AI
        digest = create_digest(articles)
        
        if digest:
            # 3. Print to terminal
            print("\n" + "="*50)
            print("DIGEST GENERATED SUCCESSFULLY")
            print("="*50 + "\n")
            print(digest)
            
            # 4. Save to a file
            with open("daily_digest.md", "w", encoding="utf-8") as f:
                f.write(digest)
            print("\n✅ Digest saved to 'daily_digest.md'")
    else:
        print("No articles were fetched. Please check your internet connection or the RSS feeds.")