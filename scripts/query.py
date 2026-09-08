import argparse
import csv
import json
import re
from pathlib import Path
from typing import Dict, List, Sequence, Set

import numpy as np

try:
    import faiss  # type: ignore
except Exception:  # pragma: no cover
    faiss = None

from embedding_backend import load_embedding_backend

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ACTIVE_VECTOR = PROJECT_ROOT / 'datasets' / 'vector_db'
BASELINE_VECTOR = PROJECT_ROOT / 'datasets' / 'baseline' / 'datasets' / 'vector_db'
DEMO_VECTOR = PROJECT_ROOT / 'datasets' / 'demo_subset' / 'vector_db'
WORKSPACES_DIR = PROJECT_ROOT / 'datasets' / 'workspaces'
MANIFEST_PATH = PROJECT_ROOT / 'datasets' / 'acts_manifest.csv'
EMBEDDINGS_FILE = 'embeddings.npy'
VECTOR_SUMMARY_FILE = 'build_summary.json'

TOKEN_RE = re.compile(r'[a-z0-9]+')
SECTION_RE = re.compile(r'\b\d+[A-Z]?\b')

LAW_ALIASES = {
    'IT_ACT': {'it act', 'information technology act', 'information technology'},
    'AADHAAR_ACT': {'aadhaar act', 'aadhaar'},
    'DPDP_ACT': {'dpdp act', 'digital personal data protection act', 'dpdp'},
    'COMPANIES_ACT': {'companies act', 'company law'},
    'ARBITRATION_ACT': {'arbitration act', 'arbitration and conciliation act', 'arbitration'},
    'SEBI_ACT': {'sebi act', 'sebi'},
    'FEMA': {'fema', 'foreign exchange management act'},
    'PMLA': {'pmla', 'prevention of money laundering act'},
    'CONSUMER_ACT': {'consumer protection act', 'consumer law'},
    'CONTRACT_ACT': {'contract act', 'indian contract act'},
}


def tokenize(text: str) -> Set[str]:
    return {match.group(0) for match in TOKEN_RE.finditer(text.lower())}


def ascii_safe(text: object) -> str:
    value = str(text)
    replacements = {
        '\u2014': '-',
        '\u2013': '-',
        '\u2015': '-',
        '\u2018': "'",
        '\u2019': "'",
        '\u201c': '"',
        '\u201d': '"',
        '\u2026': '...',
        '\xa0': ' ',
    }
    for source, target in replacements.items():
        value = value.replace(source, target)
    return value.encode('ascii', 'replace').decode('ascii')


def load_manifest() -> List[dict]:
    if not MANIFEST_PATH.exists():
        return []
    with MANIFEST_PATH.open('r', encoding='utf-8', newline='') as handle:
        return list(csv.DictReader(handle))


def build_aliases(manifest_rows: Sequence[dict]) -> Dict[str, Set[str]]:
    aliases: Dict[str, Set[str]] = {}
    for row in manifest_rows:
        law_code = row.get('law_code', '').strip().upper()
        law_name = row.get('law_name', '').strip().lower()
        generated = {
            law_name,
            re.sub(r'\s+\d{4}$', '', law_name).strip(),
            law_code.lower().replace('_', ' '),
        }
        generated.update(LAW_ALIASES.get(law_code, set()))
        aliases[law_code] = {alias.strip() for alias in generated if alias.strip()}
    return aliases


class QuerySystem:
    def __init__(self, dataset: str = 'active', *, vector_folder: Path | None = None):
        requested_dataset = dataset
        if vector_folder is None:
            if dataset.startswith('workspace:'):
                workspace_name = dataset.split(':', 1)[1].strip()
                vector_folder = WORKSPACES_DIR / workspace_name / 'vector_db'
            elif dataset == 'demo':
                vector_folder = DEMO_VECTOR
            elif dataset == 'baseline':
                vector_folder = BASELINE_VECTOR
            else:
                vector_folder = ACTIVE_VECTOR

        if dataset == 'active' and not self._vector_assets_exist(vector_folder):
            if self._vector_assets_exist(BASELINE_VECTOR):
                print('Active vector assets not found; falling back to restored baseline dataset.')
                vector_folder = BASELINE_VECTOR
                dataset = 'baseline'

        self.index_path = vector_folder / 'legal_index.faiss'
        self.embeddings_path = vector_folder / EMBEDDINGS_FILE
        self.meta_path = vector_folder / 'metadata.json'
        self.summary_path = vector_folder / VECTOR_SUMMARY_FILE
        self.dataset = dataset
        self.requested_dataset = requested_dataset

        if not self._vector_assets_exist(vector_folder):
            raise FileNotFoundError(
                f'Missing vector assets for {dataset} dataset: {self.index_path} or {self.embeddings_path} / {self.meta_path}'
            )

        with self.meta_path.open('r', encoding='utf-8') as handle:
            self.metadata = json.load(handle)
        self.vector_summary = self._load_vector_summary()
        self.backend = 'numpy'
        self.index = None
        self.embeddings = None
        self.expected_dimension = None
        if self.embeddings_path.exists():
            print('Loading NumPy embedding matrix...')
            self.embeddings = np.load(self.embeddings_path).astype('float32')
            self.backend = 'numpy'
            if len(self.embeddings.shape) == 2:
                self.expected_dimension = int(self.embeddings.shape[1])
        elif faiss is not None and self.index_path.exists():
            print('Loading FAISS index...')
            self.index = faiss.read_index(str(self.index_path))
            self.backend = 'faiss'
            self.expected_dimension = int(self.index.d)
        else:
            raise FileNotFoundError(
                f'No supported vector backend found for {dataset}: {self.index_path} / {self.embeddings_path}'
            )
        print(f'Loading embedding model for {dataset} dataset...')
        self.model = self._load_query_embedding_model()
        print(f'Embedding backend: {getattr(self.model, "backend_name", "unknown")}')
        self.manifest_rows = load_manifest()
        self.aliases_by_code = build_aliases(self.manifest_rows)
        self._query_vector_cache: Dict[str, np.ndarray] = {}
        self._search_cache: Dict[tuple[str, int], List[dict]] = {}

    @staticmethod
    def _vector_assets_exist(vector_folder: Path) -> bool:
        meta_path = vector_folder / 'metadata.json'
        faiss_path = vector_folder / 'legal_index.faiss'
        embeddings_path = vector_folder / EMBEDDINGS_FILE
        return meta_path.exists() and (faiss_path.exists() or embeddings_path.exists())

    def _load_vector_summary(self) -> Dict[str, object]:
        if not self.summary_path.exists():
            return {}
        return json.loads(self.summary_path.read_text(encoding='utf-8'))

    def _load_query_embedding_model(self):
        preferred_backend = str(self.vector_summary.get('embedding_backend', '')).strip().lower()
        preferred_device = str(self.vector_summary.get('embedding_device', 'auto')).strip().lower() or 'auto'
        if preferred_backend == 'hashing':
            return load_embedding_backend(
                preferred_backend='hashing',
                dimension=self.expected_dimension,
                preferred_device=preferred_device,
            )
        return load_embedding_backend(dimension=self.expected_dimension, preferred_device=preferred_device)

    def _encode_query(self, query: str) -> np.ndarray:
        cached = self._query_vector_cache.get(query)
        if cached is not None:
            return cached.copy()
        query_vec = self.model.encode(
            [query],
            convert_to_numpy=True,
            normalize_embeddings=True,
        ).astype('float32')
        if self.expected_dimension and query_vec.shape[1] != self.expected_dimension:
            print(
                f'Embedding dimension mismatch detected ({query_vec.shape[1]} vs {self.expected_dimension}); '
                'switching to a compatible fallback embedder.'
            )
            if self.backend == 'numpy':
                self.model = load_embedding_backend(
                    preferred_backend='hashing',
                    dimension=self.expected_dimension,
                    preferred_device='cpu',
                )
            else:
                self.model = load_embedding_backend(dimension=self.expected_dimension, preferred_device='auto')
            query_vec = self.model.encode(
                [query],
                convert_to_numpy=True,
                normalize_embeddings=True,
            ).astype('float32')
        if self.expected_dimension and query_vec.shape[1] != self.expected_dimension:
            raise RuntimeError(
                f'Query embedding dimension {query_vec.shape[1]} does not match vector dimension {self.expected_dimension}.'
            )
        self._query_vector_cache[query] = query_vec.copy()
        return query_vec

    def _act_mentions(self, query: str) -> Set[str]:
        lowered = query.lower()
        matches: Set[str] = set()
        for law_code, aliases in self.aliases_by_code.items():
            for alias in aliases:
                if alias and alias in lowered:
                    matches.add(law_code)
                    break
        return matches

    def _query_sections(self, query: str) -> Set[str]:
        return {match.group(0).upper() for match in SECTION_RE.finditer(query)}

    def _keyword_score(self, query: str, record: dict, act_mentions: Set[str], query_sections: Set[str]) -> float:
        score = 0.0
        query_lower = query.lower()
        title = str(record.get('title', ''))
        law_name = str(record.get('law_name', ''))
        law_code = str(record.get('law_code', '')).upper()
        section = str(record.get('section', '')).upper()
        preview = str(record.get('text_preview') or record.get('chunk_text') or '')
        title_lower = title.lower()
        law_name_lower = law_name.lower()
        preview_lower = preview.lower()
        query_tokens = tokenize(query)
        title_tokens = tokenize(title)
        preview_tokens = tokenize(preview[:500])

        if act_mentions and law_code in act_mentions:
            score += 0.45
        elif act_mentions and law_code not in act_mentions:
            score -= 0.10
        if query_sections and section in query_sections:
            score += 0.45
        if title_lower and title_lower in query_lower:
            score += 0.4
        if len(query_lower) > 8 and query_lower in preview_lower:
            score += 0.25

        title_overlap = len(query_tokens & title_tokens)
        preview_overlap = len(query_tokens & preview_tokens)
        if title_overlap:
            score += min(title_overlap * 0.18, 0.72)
        if preview_overlap:
            score += min(preview_overlap * 0.04, 0.28)

        common_phrases = (
            'identity theft',
            'duties of directors',
            'arbitration agreement',
            'penalty',
            'electronic record',
        )
        for phrase in common_phrases:
            if phrase in query_lower and phrase in f'{title_lower} {preview_lower}':
                score += 0.3

        if law_name_lower and law_name_lower in query_lower:
            score += 0.25
        if len(title.split()) > 14:
            score -= 0.12
        if ';' in title:
            score -= 0.10
        return score

    def _rerank(self, query: str, base_results: Sequence[dict], top_k: int) -> List[dict]:
        act_mentions = self._act_mentions(query)
        query_sections = self._query_sections(query)
        candidate_ids = {record['_meta_idx'] for record in base_results}

        lexical_candidates: List[dict] = []
        for idx, record in enumerate(self.metadata):
            keyword_score = self._keyword_score(query, record, act_mentions, query_sections)
            if keyword_score <= 0:
                continue
            lexical_candidates.append({'_meta_idx': idx, 'keyword_score': keyword_score})

        lexical_candidates.sort(key=lambda item: item['keyword_score'], reverse=True)
        for item in lexical_candidates[: max(20, top_k * 6)]:
            candidate_ids.add(item['_meta_idx'])

        combined: List[dict] = []
        base_by_idx = {record['_meta_idx']: record for record in base_results}
        for idx in candidate_ids:
            record = dict(self.metadata[idx])
            base = base_by_idx.get(idx, {})
            semantic_score = float(base.get('similarity_score', 0.0))
            keyword_score = self._keyword_score(query, record, act_mentions, query_sections)
            final_score = semantic_score + keyword_score
            record['similarity_score'] = semantic_score
            record['keyword_score'] = keyword_score
            record['final_score'] = final_score
            combined.append(record)

        combined.sort(key=lambda item: item['final_score'], reverse=True)
        return combined[:top_k]

    def search(self, query: str, top_k: int = 5):
        cache_key = (query, top_k)
        cached = self._search_cache.get(cache_key)
        if cached is not None:
            return [dict(item) for item in cached]
        search_k = max(top_k * 8, 40)
        query_vec = self._encode_query(query)
        if self.backend == 'faiss' and self.index is not None:
            scores, indices = self.index.search(query_vec, search_k)
        else:
            if self.embeddings is None:
                raise RuntimeError('Embedding matrix is not loaded.')
            similarity = np.dot(self.embeddings, query_vec[0])
            order = np.argsort(similarity)[::-1][:search_k]
            scores = np.array([similarity[order]], dtype='float32')
            indices = np.array([order], dtype='int64')
        base_results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < 0 or idx >= len(self.metadata):
                continue
            record = dict(self.metadata[idx])
            record['similarity_score'] = float(score)
            record['_meta_idx'] = idx
            base_results.append(record)
        reranked = self._rerank(query, base_results, top_k=top_k)
        act_mentions = self._act_mentions(query)
        if act_mentions:
            matched_act_results = [
                item for item in reranked if str(item.get('law_code', '')).upper() in act_mentions
            ]
            if matched_act_results:
                final_results = matched_act_results[:top_k]
                self._search_cache[cache_key] = [dict(item) for item in final_results]
                return final_results
            self._search_cache[cache_key] = []
            return []
        self._search_cache[cache_key] = [dict(item) for item in reranked]
        return reranked


def format_result(record: dict) -> str:
    citation_parts = [
        f"Act: {ascii_safe(record.get('law_name', 'Unknown'))}",
        f"Section: {ascii_safe(record.get('section', 'Unknown'))}",
    ]
    if record.get('title'):
        citation_parts.append(f"Title: {ascii_safe(record['title'])}")
    if record.get('source_file'):
        citation_parts.append(f"Source: {ascii_safe(record['source_file'])}")
    if record.get('page_start'):
        page_end = record.get('page_end') or record.get('page_start')
        citation_parts.append(f"Pages: {ascii_safe(record['page_start'])}-{ascii_safe(page_end)}")
    if record.get('chunk_id'):
        citation_parts.append(f"Chunk: {ascii_safe(record['chunk_id'])}")
    if record.get('download_url') or record.get('source_url'):
        citation_parts.append(f"Official Link: {ascii_safe(record.get('download_url') or record.get('source_url'))}")
    if record.get('similarity_score') is not None:
        citation_parts.append(f"Score: {record['similarity_score']:.3f}")
    if record.get('keyword_score') is not None:
        citation_parts.append(f"Keyword: {record['keyword_score']:.3f}")
    if record.get('final_score') is not None:
        citation_parts.append(f"Final: {record['final_score']:.3f}")

    preview = record.get('text_preview') or record.get('chunk_text') or ''
    preview = preview.replace('\n', ' ').strip()
    if preview:
        citation_parts.append(f"Preview: {ascii_safe(preview[:260])}")

    return '\n'.join(citation_parts)


def main():
    parser = argparse.ArgumentParser(description='Semantic legal search over active, baseline, demo, or workspace datasets.')
    parser.add_argument('--dataset', default='active')
    parser.add_argument('--query', help='Single query to run non-interactively.')
    parser.add_argument('--top-k', type=int, default=5)
    args = parser.parse_args()

    system = QuerySystem(dataset=args.dataset)

    if args.query:
        results = system.search(args.query, top_k=args.top_k)
        print(f'\nTop {len(results)} result(s) for: {args.query}\n')
        for idx, result in enumerate(results, start=1):
            print(f'[{idx}]')
            print(format_result(result))
            print('-' * 80)
        return

    print(f'\nLegal Semantic Search Ready ({system.dataset} dataset)')
    print("Type 'exit' to quit.\n")
    while True:
        query = input('Enter legal query: ').strip()
        if not query:
            continue
        if query.lower() == 'exit':
            break
        results = system.search(query, top_k=args.top_k)
        print('')
        for idx, result in enumerate(results, start=1):
            print(f'[{idx}]')
            print(format_result(result))
            print('-' * 80)


if __name__ == '__main__':
    main()

