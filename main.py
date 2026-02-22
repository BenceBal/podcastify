import argparse
import os
import sys
from dotenv import load_dotenv
from script_writer import ScriptDirector
from tts_engine import OpenAITTS

# Load env vars
load_dotenv()

def main():
    parser = argparse.ArgumentParser(description="Docs-to-Podcast Generator")
    parser.add_argument("input_file", help="Path to text file containing raw documentation")
    parser.add_argument("--llm-key", default=os.getenv("OPENAI_API_KEY"), help="API Key for LLM (OpenAI/Anthropic)")
    parser.add_argument("--tts-provider", default="openai", choices=["openai", "elevenlabs", "piper"], help="TTS Engine to use")
    parser.add_argument("--tts-key", default=os.getenv("OPENAI_API_KEY"), help="API Key for TTS provider")
    parser.add_argument("--model", default="gpt-4o", help="LLM Model name")
    parser.add_argument("--output", default="podcast.mp3", help="Output audio filename")

    args = parser.parse_args()

    # 1. Read Input
    if args.input_file.startswith("http"):
        from docs2pod.url_fetcher import SmartFetcher
        print(f"[*] Fetching URL: {args.input_file}")
        fetcher = SmartFetcher()
        raw_text = fetcher.fetch(args.input_file)
        if not raw_text:
            sys.exit(1)
    elif not os.path.exists(args.input_file):
        print(f"[!] Input file not found: {args.input_file}")
        sys.exit(1)
    else:
        with open(args.input_file, "r", encoding="utf-8") as f:
            raw_text = f.read()

    # 2. Initialize Components
    director = ScriptDirector(api_key=args.llm_key, model=args.model)
    
    if args.tts_provider == "openai":
        tts = OpenAITTS(api_key=args.tts_key)
    else:
        print(f"[!] TTS provider '{args.tts_provider}' not implemented yet.")
        sys.exit(1)

    # 3. Execution
    print("--- 🎬 ACTION! ---")
    
    # Step A: Rewrite
    script = director.rewrite_for_audio(raw_text)
    if not script:
        sys.exit(1)
        
    print("\n--- SCRIPT PREVIEW ---\n")
    print(script[:500] + "...\n")
    
    # Step B: Synthesize
    tts.generate_audio(script, args.output)
    print(f"--- ✅ CUT! PRINT IT! ({args.output}) ---")

if __name__ == "__main__":
    main()
