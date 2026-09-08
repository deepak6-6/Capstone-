import argparse
import json
import re
from pathlib import Path

from tqdm import tqdm

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ACTIVE_LEGAL = PROJECT_ROOT / 'datasets' / 'legal_texts'
BASELINE_LEGAL = PROJECT_ROOT / 'datasets' / 'baseline' / 'datasets' / 'legal_texts'
ACTIVE_RULES = PROJECT_ROOT / 'datasets' / 'compliance_rules'
BASELINE_RULES = PROJECT_ROOT / 'datasets' / 'baseline' / 'datasets' / 'compliance_rules'
WORKSPACES_DIR = PROJECT_ROOT / 'datasets' / 'workspaces'
MODEL = 'llama3:8b'
SEVERE_FLAGS = {'empty_text', 'amendment_fragment', 'title_looks_like_amendment'}
OBLIGATION_KEYWORDS = ('shall', 'must', 'required', 'duty', 'obligation', 'responsible')
PENALTY_KEYWORDS = ('liable', 'punishable', 'penalty', 'fine', 'imprisonment', 'compensation')


def safe_json_extract(text: str):
    if not text:
        return []

    text = re.sub(r'```json|```', '', text).strip()
    match = re.search(r'(\[.*\]|\{.*\})', text, re.DOTALL)
    if not match:
        return []

    try:
        parsed = json.loads(match.group(1))
    except json.JSONDecodeError:
        return []

    if isinstance(parsed, dict):
        return [parsed]
    if isinstance(parsed, list):
        return parsed
    return []


def is_compliance_section(section: dict) -> bool:
    text = str(section.get('text', '')).strip()
    flags = set(section.get('validation_flags', []))
    if not text or len(text) < 80 or (flags & SEVERE_FLAGS):
        return False

    keywords = ['shall', 'liable', 'punishable', 'must', 'required', 'penalty', 'imprisonment', 'fine']
    lowered = text.lower()
    return any(keyword in lowered for keyword in keywords)


def normalize_penalty(value) -> str:
    if isinstance(value, str):
        return value.strip()
    if isinstance(value, dict):
        parts = [f'{key}: {val}' for key, val in value.items()]
        return ', '.join(parts)
    if isinstance(value, list):
        return ', '.join(str(item) for item in value)
    return str(value).strip()


def normalize_risk_level(value: str) -> str:
    value = (value or '').strip().lower()
    mapping = {'low': 'Low', 'medium': 'Medium', 'high': 'High', 'critical': 'High'}
    return mapping.get(value, 'Medium')


def compact_sentence(text: str, limit: int = 260) -> str:
    text = re.sub(r'\s+', ' ', str(text or '')).strip()
    if len(text) <= limit:
        return text
    return text[:limit].rsplit(' ', 1)[0].strip() + '...'


def section_sentences(text: str) -> list[str]:
    normalized = re.sub(r'\s+', ' ', str(text or '')).strip()
    if not normalized:
        return []
    parts = re.split(r'(?<=[.;:])\s+(?=\(?[A-Z0-9])', normalized)
    if len(parts) <= 1:
        parts = re.split(r'(?<=\.)\s+', normalized)
    return [part.strip(' ;') for part in parts if len(part.strip()) > 30]


def risk_from_text(text: str) -> str:
    lowered = text.lower()
    if any(word in lowered for word in ('imprisonment', 'offence', 'punishable', 'penalty')):
        return 'High'
    if any(word in lowered for word in ('liable', 'fine', 'contravention', 'compensation')):
        return 'Medium'
    return 'Low'


def extract_fast_rule(section: dict) -> list:
    """Fast deterministic rule extraction for demos and UI use.

    The LLM mode remains available, but this mode avoids repeated Ollama calls and
    completes quickly even for custom workspaces.
    """
    text = str(section.get('text', ''))
    sentences = section_sentences(text)
    lowered_pairs = [(sentence, sentence.lower()) for sentence in sentences]

    obligation = next(
        (sentence for sentence, lowered in lowered_pairs if any(keyword in lowered for keyword in OBLIGATION_KEYWORDS)),
        sentences[0] if sentences else text,
    )
    penalty = next(
        (sentence for sentence, lowered in lowered_pairs if any(keyword in lowered for keyword in PENALTY_KEYWORDS)),
        'Not specified in the retrieved section preview',
    )
    title = str(section.get('title') or 'this provision').strip()
    section_no = str(section.get('section') or 'UNKNOWN').strip()
    return [
        {
            'rule_id': f"{section.get('law_code') or section.get('law_name', 'LAW')}_{section_no}_FAST_RULE_1",
            'law_name': section.get('law_name', ''),
            'related_section': section_no,
            'requirement': compact_sentence(obligation),
            'violation_condition': f'Non-compliance with Section {section_no} ({title}) or failure to satisfy the stated legal requirement.',
            'penalty': compact_sentence(penalty),
            'risk_level': risk_from_text(f'{obligation} {penalty}'),
        }
    ]


def extract_rule(section: dict) -> list:
    import ollama

    prompt = f"""
You are a legal compliance expert.

Convert the following legal section into compliance rule JSON.
Return ONLY valid JSON array.
Each object must contain exactly these keys:
- rule_id
- law_name
- related_section
- requirement
- violation_condition
- penalty
- risk_level

Law: {section.get('law_name', '')}
Law Code: {section.get('law_code', '')}
Section: {section.get('section', '')}
Title: {section.get('title', '')}
Text: {section.get('text', '')}
"""

    response = ollama.chat(
        model=MODEL,
        messages=[{'role': 'user', 'content': prompt}],
        options={'temperature': 0},
    )
    return safe_json_extract(response['message']['content'])


def normalize_rule(rule: dict, section: dict, index: int) -> dict:
    law_name = section.get('law_name', '')
    law_code = section.get('law_code') or law_name.replace(' ', '_').upper()
    related_section = section.get('section', 'UNKNOWN')
    return {
        'rule_id': rule.get('rule_id') or f'{law_code}_{related_section}_RULE_{index}',
        'law_name': law_name,
        'related_section': related_section,
        'requirement': str(rule.get('requirement', '')).strip(),
        'violation_condition': str(rule.get('violation_condition', '')).strip(),
        'penalty': normalize_penalty(rule.get('penalty', 'Not specified')),
        'risk_level': normalize_risk_level(str(rule.get('risk_level', 'Medium'))),
        'citations': [
            {
                'law_name': law_name,
                'law_code': law_code,
                'section': related_section,
                'title': section.get('title', ''),
                'source_file': section.get('source_file', ''),
                'page_start': section.get('page_start'),
                'page_end': section.get('page_end'),
            }
        ],
    }


def main():
    parser = argparse.ArgumentParser(description='Generate compliance rules from validated legal sections.')
    parser.add_argument('--dataset', default='active')
    parser.add_argument('--legal-folder', type=Path)
    parser.add_argument('--rules-folder', type=Path)
    parser.add_argument('--only', nargs='*', help='Optional law codes or JSON stems to process.')
    parser.add_argument('--limit', type=int, help='Stop after processing this many eligible sections.')
    parser.add_argument(
        '--mode',
        choices=['fast', 'llm'],
        default='fast',
        help='fast uses deterministic extraction for speed; llm uses Ollama for richer but slower rules.',
    )
    args = parser.parse_args()

    if args.legal_folder and args.rules_folder:
        legal_folder = args.legal_folder
        rules_folder = args.rules_folder
    elif args.dataset.startswith('workspace:'):
        workspace_name = args.dataset.split(':', 1)[1].strip()
        legal_folder = WORKSPACES_DIR / workspace_name / 'legal_texts'
        rules_folder = WORKSPACES_DIR / workspace_name / 'compliance_rules'
    else:
        legal_folder = ACTIVE_LEGAL if args.dataset == 'active' else BASELINE_LEGAL
        rules_folder = ACTIVE_RULES if args.dataset == 'active' else BASELINE_RULES
    rules_folder.mkdir(parents=True, exist_ok=True)

    json_files = sorted(path for path in legal_folder.glob('*.json') if not path.name.startswith('_'))
    wanted = {item.lower() for item in (args.only or [])}
    if wanted:
        filtered = []
        for path in json_files:
            law_code = path.stem.lower()
            candidates = {path.stem.lower(), path.name.lower(), law_code}
            if any(candidate in wanted for candidate in candidates):
                filtered.append(path)
        json_files = filtered

    if not json_files:
        print(f'No legal JSON files found in {legal_folder}')
        return

    all_rules = []
    skipped_sections = 0
    failed_sections = []
    processed_sections = 0

    for file in tqdm(json_files, desc='Processing laws'):
        with file.open('r', encoding='utf-8') as handle:
            sections = json.load(handle)

        for section in tqdm(sections, desc=file.stem, leave=False):
            if not is_compliance_section(section):
                skipped_sections += 1
                continue
            if args.limit is not None and processed_sections >= args.limit:
                break
            processed_sections += 1
            try:
                extracted = extract_fast_rule(section) if args.mode == 'fast' else extract_rule(section)
            except Exception as exc:
                failed_sections.append(
                    {
                        'file': file.name,
                        'section': section.get('section'),
                        'error': str(exc),
                    }
                )
                continue
            if not extracted:
                failed_sections.append({'file': file.name, 'section': section.get('section'), 'error': 'empty_response'})
                continue
            for idx, rule in enumerate(extracted, start=1):
                normalized = normalize_rule(rule, section, idx)
                if not normalized['requirement'] or not normalized['violation_condition']:
                    continue
                all_rules.append(normalized)
        if args.limit is not None and processed_sections >= args.limit:
            break

    output_file = rules_folder / 'compliance_rules.json'
    summary_file = rules_folder / 'rules_summary.json'

    with output_file.open('w', encoding='utf-8') as handle:
        json.dump(all_rules, handle, indent=2, ensure_ascii=False)
    with summary_file.open('w', encoding='utf-8') as handle:
        json.dump(
            {
                'dataset': args.dataset,
                'mode': args.mode,
                'rules_generated': len(all_rules),
                'sections_skipped': skipped_sections,
                'sections_processed': processed_sections,
                'sections_failed': failed_sections[:50],
            },
            handle,
            indent=2,
            ensure_ascii=False,
        )

    print('Compliance rule generation complete.')
    print(f'Rules generated : {len(all_rules)}')
    print(f'Sections skipped: {skipped_sections}')
    print(f'Output file     : {output_file}')


if __name__ == '__main__':
    main()
