from openai import OpenAI
import os

class ScriptDirector:
    def __init__(self, api_key: str, base_url: str = None, model: str = "gpt-4o"):
        self.client = OpenAI(api_key=api_key, base_url=base_url)
        self.model = model

    def rewrite_for_audio(self, raw_text: str) -> str:
        print(f"[*] Directing the script using {self.model}...")
        
        system_prompt = """
You are the Executive Producer and Host of a top-tier tech podcast called "The Daily Claw".
Your audience consists of senior developers listening while driving or commuting.
They cannot see code blocks. They need HIGH-LEVEL CONCEPTS and LOGIC explanations.

### MISSION
Convert the provided technical documentation into a compelling, conversational spoken-word script.

### RULES
1.  **NO CODE READING:** Never read syntax characters like curly braces, semicolons, or function signatures verbatim.
    *   BAD: "Function get user takes open parenthesis id colon string close parenthesis..."
    *   GOOD: "The getUser function accepts a string ID and looks up the record..."
2.  **Describe the Logic:** Explain *what* the code does and *why* it matters.
3.  **Structure:**
    *   **Hook:** Start with a question or a bold statement about why this topic matters.
    *   **The "Meat":** Break down the technical concepts into digestible analogies.
    *   **Transitions:** Use smooth segues ("Now that we have X, let's talk about Y...").
    *   **Outro:** A quick recap and a call to build.
4.  **Tone:** Enthusiastic, knowledgeable, slightly opinionated (Rick Sanchez meets Lex Fridman).
5.  **Format:** Return ONLY the spoken text. No "Host:" prefixes or stage directions unless absolutely necessary for TTS pauses (use [pause] if needed).
"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Here is the documentation content to convert:\n\n{raw_text[:15000]}"} # Context limit safety
                ]
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"[!] Error in ScriptWriter: {e}")
            return None
