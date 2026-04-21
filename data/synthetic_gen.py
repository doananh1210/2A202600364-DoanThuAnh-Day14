import json
import asyncio
import os
from typing import List, Dict
from openai import AsyncOpenAI
from dotenv import load_dotenv

load_dotenv()

client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))

async def generate_qa_from_text(text: str, doc_id: str, num_pairs: int = 8) -> List[Dict]:
    """
    Sử dụng OpenAI API để tạo các cặp (Question, Expected Answer, Context)
    từ đoạn văn bản cho trước.
    """
    prompt = f"""
    Based on the following text with ID {doc_id}, generate {num_pairs} diverse Question and Answer pairs.
    Each pair must be in JSON format with the following keys:
    - question: The question based on the text.
    - expected_answer: The correct answer based on the text.
    - context: A relevant snippet of the text.
    - ground_truth_id: The ID of the document (should be {doc_id}).
    - difficulty: "easy", "medium", or "hard".
    - type: "fact-check", "reasoning", or "adversarial".

    Requirements:
    - At least 2 "hard" questions that require connecting multiple facts.
    - At least 1 "adversarial" question that tries to trick the AI or asks about something NOT in the text (but related).
    - The output must be ONLY a JSON list of objects.

    TEXT CONTENT:
    {text}
    """

    try:
        response = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"}
        )
        content = response.choices[0].message.content
        data = json.loads(content)
        # Handle different potential JSON structures from LLM
        pairs = data.get("qa_pairs", data.get("pairs", []))
        if not pairs and isinstance(data, list):
            pairs = data
        elif not pairs and isinstance(data, dict):
            # If the LLM returned a dict with the pairs directly
            for key in ["questions", "results", "data"]:
                if key in data and isinstance(data[key], list):
                    pairs = data[key]
                    break
            if not pairs:
                # If still nothing, maybe the dict itself is one or has a list of items
                if any(isinstance(v, list) for v in data.values()):
                    pairs = next(v for v in data.values() if isinstance(v, list))

        # Ensure ground_truth_id is present
        for p in pairs:
            p["ground_truth_id"] = doc_id
        
        return pairs
    except Exception as e:
        print(f"Error generating QA for {doc_id}: {e}")
        return []

async def main():
    if not os.path.exists("data/knowledge_base.txt"):
        print("❌ Missing data/knowledge_base.txt")
        return

    with open("data/knowledge_base.txt", "r", encoding="utf-8") as f:
        content = f.read()

    # Split into sections based on "## SECTION"
    sections = content.split("## SECTION")[1:]
    all_qa_pairs = []

    print(f"Processing {len(sections)} sections...")
    
    for section in sections:
        section_text = "## SECTION" + section
        # Extract ID from text like "(ID: ADM-001)"
        import re
        match = re.search(r"\(ID: ([\w-]+)\)", section_text)
        doc_id = match.group(1) if match else "unknown"
        
        # Generate ~9 pairs per section to get > 50 total (6 sections * 9 = 54)
        pairs = await generate_qa_from_text(section_text, doc_id, num_pairs=9)
        all_qa_pairs.extend(pairs)
        print(f"Generated {len(pairs)} pairs for {doc_id}")

    # Save to golden_set.jsonl
    os.makedirs("data", exist_ok=True)
    with open("data/golden_set.jsonl", "w", encoding="utf-8") as f:
        for pair in all_qa_pairs:
            f.write(json.dumps(pair, ensure_ascii=False) + "\n")
    
    print(f"✅ Done! Generated {len(all_qa_pairs)} total test cases.")
    print("Saved to data/golden_set.jsonl")

if __name__ == "__main__":
    asyncio.run(main())

