"""
로컬 Elasticsearch에 full_documents 인덱스를 생성하고
docs/FunctionalSpecification/*.md 문서를 적재하는 스크립트

사용법: python scripts/seed_elasticsearch.py
"""
import os
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ.setdefault("ES_HOST", "localhost")

from clients.elasticsearch_client import elasticsearch_client  # noqa: E402

DOCS_DIR = Path(__file__).resolve().parent.parent / "docs" / "FunctionalSpecification"

INDEX_BODY = {
    "settings": {
        "analysis": {
            "analyzer": {
                "mixed_analyzer": {
                    "type": "custom",
                    "tokenizer": "standard",
                    "filter": ["lowercase", "cjk_bigram"],
                },
                "code_analyzer": {
                    "type": "custom",
                    "tokenizer": "code_tokenizer",
                    "filter": ["lowercase"],
                },
            },
            "tokenizer": {
                "code_tokenizer": {"type": "pattern", "pattern": "[^A-Za-z0-9_]+"}
            },
        }
    },
    "mappings": {
        "properties": {
            "document_id": {"type": "keyword"},
            "title": {
                "type": "text",
                "fields": {"mixed": {"type": "text", "analyzer": "mixed_analyzer"}},
            },
            "content": {
                "type": "text",
                "fields": {
                    "mixed": {"type": "text", "analyzer": "mixed_analyzer"},
                    "code": {"type": "text", "analyzer": "code_analyzer"},
                },
            },
            "metadata": {"type": "object"},
        }
    },
}


def main():
    es = elasticsearch_client.client
    index = elasticsearch_client.index_name

    if es.indices.exists(index=index):
        es.indices.delete(index=index)
    es.indices.create(index=index, body=INDEX_BODY)

    for path in sorted(DOCS_DIR.glob("*.md")):
        content = path.read_text(encoding="utf-8")
        title = next(
            (line.lstrip("# ").strip() for line in content.splitlines() if line.startswith("#")),
            path.stem,
        )
        es.index(
            index=index,
            id=path.stem,
            document={
                "document_id": path.stem,
                "title": title,
                "content": content,
                "metadata": {
                    "filename": path.name,
                    "indexed_at": datetime.now().isoformat(),
                },
            },
        )
        print(f"indexed: {path.stem} ({title})")

    es.indices.refresh(index=index)
    print(f"total: {es.count(index=index)['count']} docs in '{index}'")


if __name__ == "__main__":
    main()
