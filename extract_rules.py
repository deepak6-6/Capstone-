import json
import ollama
import re

INPUT_PATH = "datasets/legal_texts/it_act_enriched.json"
OUTPUT_PATH = "datasets/compliance_rules/auto_it_rules_raw.json"

with open(INPUT_PATH, "r", encoding="utf-8") as f:
    sections = json.load(f)

rules = []

def is_obligation(text):
    keywords = ["shall", "liable", "punishable", "must", "required"]
    return any(k in text.lower() for k in keywords)

for sec in sections:
    if not is_obligation(sec["text"]):
        continue

    prompt = f"""
You are a legal compliance expert.

Convert this legal section into a structured compliance rule.

Section: {sec['section']}
Title: {sec['title']}
Text: {sec['text']}

Return JSON with:
rule_id,
law_name,
related_section,
requirement,
violation_condition,
penalty,
risk_level (Low/Medium/High)

Return ONLY vaid JSON array. No additional text. No markdown.
"""

    response = ollama.chat(
        model="llama3:8b",
        messages=[{"role": "user", "content": prompt}],
        options={"temperature": 0}
    )

    content = response["message"]["content"]
    # print(content)
    # Clean possible markdown
    content = re.sub(r"```json|```", "", content).strip()
    match = re.search(r"\[.*\]|\{.*\}", content, re.DOTALL)

    try:
        rule = json.loads(match.group(0))
        rules.append(rule)
        print(f"✅ Section {sec['section']} processed")
    except:
        print(content)
        print(f"⚠ Failed parsing Section {sec['section']}")

with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
    json.dump(rules, f, indent=2)

print(f"\n🎉 Extracted {len(rules)} raw rules")