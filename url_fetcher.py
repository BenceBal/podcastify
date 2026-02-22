import requests
from bs4 import BeautifulSoup
import re

class SmartFetcher:
    def __init__(self):
        pass

    def fetch(self, url: str) -> str:
        print(f"[*] Fetching {url}...")
        try:
            # Fake User-Agent to avoid 403s
            headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
            response = requests.get(url, headers=headers, timeout=15)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # 1. Find Main Content
            # Heuristics: Look for <main>, <article>, or role="main"
            content = soup.find('main') or soup.find('article') or soup.find('div', role='main')
            
            if not content:
                # Fallback: Look for the div with the most text
                # (Simple heuristic)
                print("[!] Warning: Could not auto-detect <main>. Using body (might be noisy).")
                content = soup.body

            # 2. Cleanup (Remove Nav, Footer, Sidebar)
            for tag in content.find_all(['nav', 'footer', 'aside', 'script', 'style']):
                tag.decompose()
            
            # 3. Extract Text with Structure
            # We want to preserve headers to help the LLM understand structure.
            text = ""
            for element in content.descendants:
                if element.name in ['h1', 'h2', 'h3']:
                    text += f"\n\n# {element.get_text(strip=True)}\n"
                elif element.name == 'p':
                    text += f"{element.get_text(strip=True)}\n"
                elif element.name == 'li':
                    text += f"- {element.get_text(strip=True)}\n"
                elif element.name == 'pre':
                    # Simplify code blocks to save tokens
                    # Instead of the full code, just a placeholder
                    # text += "\n[Code Block: Implementation Details]\n"
                    # Or keep it if you want the LLM to summarize it. Let's keep it but truncate.
                    code_text = element.get_text(strip=True)[:200] 
                    text += f"\n```\n{code_text}...\n```\n"

            # 4. Token Safety Check
            # If > 15,000 chars, truncate or warn.
            if len(text) > 15000:
                print(f"[!] Content is long ({len(text)} chars). Truncating to first 15k chars to save tokens.")
                text = text[:15000] + "\n... [Truncated]"
                
            return text

        except Exception as e:
            print(f"[!] Error fetching URL: {e}")
            return None
