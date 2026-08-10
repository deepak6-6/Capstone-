import argparse
import json
from pathlib import Path
from typing import List

import numpy as np
from tqdm import tqdm

try:
    import faiss  # type: ignore
except Exception:  # pragma: no cover
    faiss = None

from embedding_backend import load_embedding_backend, resolve_device

PROJECT_ROOT = Path(__file__).resolve().parents[1]
LEGAL_FOLDER = PROJECT_ROOT / 'datasets' / 'legal_texts'
VECTOR_FOLDER = PROJECT_ROOT / 'datasets' / 'vector_db'
VECTOR_FOLDER.mkdir(parents=True, exist_ok=True)
EMBEDDINGS_FILE = 'embeddings.npy'

SEVERE_FLAGS = {'empty_text', 'amendment_fragment', 'title_looks_like_amendment'}


def load_embedding_model(device: str = 'auto'):
    return load_embedding_backend(preferred_device=device)


def chunk_text(text: str, chunk_size: int = 220, overlap: int = 40):
    words = text.split()
    if not words:
        return []

    chunks = []
    step = max(1, chunk_size - overlap)
    for start in range(0, len(words), step):
        window = words[start:start + chunk_size]
        if not window:
            continue
        chunks.append(' '.join(window))
        if start + chunk_size >= len(words):
            break
    return chunks


def is_indexable(section: dict) -> bool:
    flags = set(section.get('validation_flags', []))
    text = str(section.get('text', '')).strip()
    return bool(text) and len(text) >= 80 and not (flags & SEVERE_FLAGS)


def build_chunk_record(section: dict, chunk: str, chunk_index: int) -> dict:
    doc_id = section.get('doc_id') or f"{section.get('law_code', 'LAW')}_{section.get('section', 'UNKNOWN')}"
    return {
        'doc_id': doc_id,
        'law_name': section.get('law_name', ''),
        'law_code': section.get('law_code', ''),
        'section': section.get('section', ''),
        'title': section.get('title', ''),
        'source_file': section.get('source_file', ''),
        'source_domain': section.get('source_domain', ''),
        'source_url': section.get('source_url', ''),
        'download_url': section.get('download_url', ''),
        'official_status': section.get('official_status', 'official'),
        'subcategory': section.get('subcategory', ''),
        'page_start': section.get('page_start'),
        'page_end': section.get('page_end'),
        'validation_flags': section.get('validation_flags', []),
        'chunk_id': f'{doc_id}_chunk_{chunk_index}',
        'chunk_index': chunk_index,
        'chunk_text': chunk,
        'text_preview': chunk[:240],
    }


def collect_json_files(legal_folder: Path) -> List[Path]:
    return sorted(
        path for path in legal_folder.glob('*.json')
        if not path.name.startswith('_')
    )


def build_vector_database(legal_folder: Path, vector_folder: Path, device: str = 'auto') -> dict:
    vector_folder.mkdir(parents=True, exist_ok=True)
    json_files = collect_json_files(legal_folder)

    if not json_files:
        raise FileNotFoundError(f'No legal JSON files found in {legal_folder}')

    resolved_device = resolve_device(device)
    print('Loading embedding model...')
    model = load_embedding_model(device=resolved_device)
    print(f'Embedding backend: {getattr(model, "backend_name", "unknown")}')
    print(f'Embedding device : {getattr(model, "device_name", getattr(model, "device", resolved_device))}')

    all_chunk_records = []
    all_texts = []
    skipped_sections = 0

    for file in tqdm(json_files, desc=f'Processing {legal_folder.name} JSON files'):
        with file.open('r', encoding='utf-8') as handle:
            sections = json.load(handle)

        for section in sections:
            if not is_indexable(section):
                skipped_sections += 1
                continue

            text_chunks = chunk_text(str(section.get('text', '')))
            for idx, chunk in enumerate(text_chunks):
                all_chunk_records.append(build_chunk_record(section, chunk, idx))
                all_texts.append(chunk)

    if not all_chunk_records:
        raise RuntimeError(
            f'No indexable sections found in {legal_folder}. '
            'Run build_pipeline.py first or inspect validation flags.'
        )

    print(f'Generating embeddings for {len(all_chunk_records)} chunks...')
    embeddings = model.encode(
        all_texts,
        batch_size=32,
        show_progress_bar=True,
        convert_to_numpy=True,
        normalize_embeddings=True,
    ).astype('float32')

    index_path = vector_folder / 'legal_index.faiss'
    embeddings_path = vector_folder / EMBEDDINGS_FILE
    meta_path = vector_folder / 'metadata.json'
    summary_path = vector_folder / 'build_summary.json'

    backend = 'numpy'
    np.save(embeddings_path, embeddings)
    if faiss is not None:
        index = faiss.IndexFlatIP(embeddings.shape[1])
        index.add(embeddings)
        faiss.write_index(index, str(index_path))
        backend = 'faiss'

    with meta_path.open('w', encoding='utf-8') as handle:
        json.dump(all_chunk_records, handle, indent=2, ensure_ascii=False)
    summary = {
        'backend': backend,
        'embedding_backend': getattr(model, 'backend_name', 'unknown'),
        'embedding_device': getattr(model, 'device_name', getattr(model, 'device', resolved_device)),
        'legal_folder': str(legal_folder),
        'vector_folder': str(vector_folder),
        'json_files': [file.name for file in json_files],
        'chunks_indexed': len(all_chunk_records),
        'skipped_sections': skipped_sections,
        'index_path': str(index_path) if backend == 'faiss' else '',
        'embeddings_path': str(embeddings_path),
        'metadata_path': str(meta_path),
    }
    with summary_path.open('w', encoding='utf-8') as handle:
        json.dump(summary, handle, indent=2, ensure_ascii=False)

    print(f'Vector database created successfully using {backend}.')
    print(f'Chunks indexed : {len(all_chunk_records)}')
    print(f'Skipped sections: {skipped_sections}')
    if backend == 'faiss':
        print(f'Index saved to : {index_path}')
    else:
        print(f'Embeddings saved: {embeddings_path}')
    return summary


def main():
    parser = argparse.ArgumentParser(description='Build a FAISS vector index from extracted legal JSON files.')
    parser.add_argument('--legal-folder', type=Path, default=LEGAL_FOLDER)
    parser.add_argument('--vector-folder', type=Path, default=VECTOR_FOLDER)
    parser.add_argument('--device', choices=['auto', 'cpu', 'cuda'], default='auto')
    args = parser.parse_args()

    build_vector_database(args.legal_folder, args.vector_folder, device=args.device)


if __name__ == '__main__':
    main()
