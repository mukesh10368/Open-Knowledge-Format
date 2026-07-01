# src/app.py

from pathlib import Path
import re
from azure_client import get_client

# ---------- STEP 1: Search local OKF knowledge ----------
def search_okf(bundle_path, query, top_k=3):
    terms = re.findall(r"\w+", query.lower())
    results = []

    for file in Path(bundle_path).rglob("*.md"):
        text = file.read_text(encoding="utf-8", errors="ignore").lower()

        score = sum(text.count(t) for t in terms)
        if score > 0:
            results.append((score, str(file), text[:1500]))  # keep snippet

    results.sort(reverse=True)
    return results[:top_k]


# ---------- STEP 2: Build Prompt ----------
def build_prompt(query, contexts):
    context_text = "\n\n".join([c[2] for c in contexts])

    prompt = f"""
You are an expert AI assistant helping with MCP (Model Context Protocol).

Use ONLY the provided context to answer.

Context:
{context_text}

Question:
{query}

Answer clearly and precisely.
"""

    return prompt


# ---------- STEP 3: Call Azure OpenAI ----------
def ask_model(prompt):
    client = get_client()

    response = client.chat.completions.create(
        model="YOUR_MODEL_NAME",  # e.g. gpt-4 or gpt-35-turbo
        messages=[
            {"role": "system", "content": "You are a helpful AI assistant"},
            {"role": "user", "content": prompt}
        ],
        temperature=0.2
    )

    return response.choices[0].message.content


# ---------- MAIN FUNCTION ----------
def query_app(user_query):
    bundle_path = "okf_bundle"

    contexts = search_okf(bundle_path, user_query)
    prompt = build_prompt(user_query, contexts)
    answer = ask_model(prompt)

    return answer


if __name__ == "__main__":
    while True:
        q = input("\nAsk your question: ")
        if q.lower() == "exit":
            break
        print("\nAnswer:\n", query_app(q))