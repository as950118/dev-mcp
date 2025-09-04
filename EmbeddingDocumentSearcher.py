import logging
import os
import glob
import re
from typing import List, Dict
import numpy as np
from sentence_transformers import SentenceTransformer

logger = logging.getLogger(__name__)


class EmbeddingDocumentSearcher:
    def __init__(
        self,
        model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
        title_weight: float = 0.2,
        body_weight: float = 0.3,
        filename_weight: float = 0.5,
    ):
        """
        :param model_name: Sentence-Transformers 모델 이름
        :param title_weight: 제목 임베딩 가중치 (0~1)
        :param body_weight: 본문 임베딩 가중치 (0~1)
        :param filename_weight: 파일명 임베딩 가중치 (0~1)
        """
        if title_weight < 0 or body_weight < 0 or filename_weight < 0:
            raise ValueError("각 가중치는 0 이상이어야 합니다.")
        s = float(title_weight + body_weight + filename_weight)
        if s <= 0:
            raise ValueError("title_weight + body_weight + filename_weight > 0 이어야 합니다.")

        self.model = SentenceTransformer(model_name)
        # 합이 1이 되도록 정규화
        self.title_w = float(title_weight / s)
        self.body_w = float(body_weight / s)
        self.fname_w = float(filename_weight / s)

    @staticmethod
    def _read_file_text(path: str) -> str:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()

    @staticmethod
    def _guess_title_from_markdown(text: str, fallback: str) -> str:
        for line in text.splitlines():
            s = line.strip()
            if s.startswith("#"):
                return s.lstrip("#").strip()
        return fallback

    @staticmethod
    def _split_sentences(text: str) -> List[str]:
        _SENT_SPLIT = re.compile(r"(?<=[.!?。！？])\s+|\n+")
        sents = [s.strip() for s in _SENT_SPLIT.split(text) if s.strip()]
        return sents if sents else [text.strip()]

    def _make_snippet(self, text: str, q_vec: np.ndarray, char_limit: int = 220) -> str:
        if not text.strip():
            return ""
        sents = self._split_sentences(text)
        s_vecs = self.model.encode(sents, normalize_embeddings=True)
        sims = np.dot(s_vecs, q_vec)
        best_idx = int(np.argmax(sims))
        cand = sents[best_idx]
        return cand[:char_limit].rstrip() + ("…" if len(cand) > char_limit else "")

    @staticmethod
    def _renorm(v: np.ndarray) -> np.ndarray:
        """가중합 후 L2 정규화 (0벡터 안전 처리)."""
        n = np.linalg.norm(v)
        return v if n == 0.0 else (v / n)

    def search_documents(
        self,
        query: str,
        documents_dir: str,
        file_pattern: str = "*.md",
        top_k: int = 3
    ) -> List[Dict]:
        """
        디렉터리 내 문서들에서 쿼리와 가장 유사한 상위 문서를 반환
        (제목/본문/파일명을 각각 임베딩 후 가중 평균으로 문서 벡터 구성)
        """
        if not os.path.isdir(documents_dir):
            return []

        # 파일 목록
        paths = glob.glob(os.path.join(documents_dir, file_pattern), recursive=True)
        paths = [p for p in paths if not os.path.basename(p).startswith(".")]
        if not paths:
            return []

        # 파일 내용, 제목, 파일명 분리
        bodies, titles, fnames = [], [], []
        for p in paths:
            txt = self._read_file_text(p)
            title = self._guess_title_from_markdown(txt, os.path.basename(p))
            bodies.append(txt if txt is not None else "")
            titles.append(title if title is not None else "")
            fnames.append(os.path.basename(p))

        # 쿼리 임베딩 (정규화)
        q_vec = self.model.encode([query], normalize_embeddings=True)[0]

        # 제목/본문/파일명 각각 임베딩 (정규화)
        title_vecs = self.model.encode(titles, normalize_embeddings=True, show_progress_bar=len(paths) > 30)
        body_vecs  = self.model.encode(bodies, normalize_embeddings=True, show_progress_bar=False)
        fname_vecs = self.model.encode(fnames, normalize_embeddings=True, show_progress_bar=False)

        # 가중합 → 재정규화한 문서 벡터 구성
        # combined = renorm( title_w * title_vec + body_w * body_vec + fname_w * fname_vec )
        doc_vecs = []
        for tv, bv, fv in zip(title_vecs, body_vecs, fname_vecs):
            combined = self.title_w * tv + self.body_w * bv + self.fname_w * fv
            doc_vecs.append(self._renorm(combined))
        doc_vecs = np.vstack(doc_vecs)  # (N, dim)

        # 코사인 유사도 (정규화되어 있으므로 내적 = 코사인)
        sims = np.dot(doc_vecs, q_vec)

        # 점수 로그
        for path, score in zip(paths, sims):
            logger.info(f"[검색 점수] {os.path.basename(path)} => {score:.4f}")

        # 상위 top_k
        order = np.argsort(-sims)[:max(1, top_k)]

        # 스니펫은 본문 기반으로 추출(문장 임베딩 vs q_vec)
        results = []
        for idx in order:
            snippet = self._make_snippet(bodies[idx], q_vec, char_limit=220)
            results.append({
                "path": paths[idx],
                "title": titles[idx],
                "filename": fnames[idx],
                "score": float(sims[idx]),
                "snippet": snippet
            })

        logger.info(results)
        return results
