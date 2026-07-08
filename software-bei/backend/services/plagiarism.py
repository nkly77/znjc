import hashlib
import os
import re
from typing import List, Tuple

UPLOAD_DIR = "uploads"


def _tokenize(code: str) -> List[str]:
    code = re.sub(r'"[^"]*"', "", code)
    code = re.sub(r"'[^']*'", "", code)
    code = re.sub(r"#[^\n]*", "", code)
    code = re.sub(r"/\*.*?\*/", "", code, flags=re.DOTALL)
    tokens = re.findall(r"[a-zA-Z_]\w*|[{}()\[\];,=+\-*/%<>!&|^~.:]", code)
    return tokens


def _normalize_tokens(tokens: List[str]) -> List[str]:
    norm_map = {
        "for": "KW", "while": "KW", "if": "KW", "else": "KW", "elif": "KW",
        "def": "KW", "class": "KW", "return": "KW", "import": "KW",
        "function": "KW", "var": "KW", "let": "KW", "const": "KW",
        "int": "TYPE", "float": "TYPE", "str": "TYPE", "bool": "TYPE",
        "void": "TYPE", "string": "TYPE", "number": "TYPE",
    }
    return [norm_map.get(t, "ID" if re.match(r"^[a-zA-Z_]", t) else t) for t in tokens]


def _n_gram_fingerprint(tokens: List[str], n: int = 5, k: int = 50) -> set:
    if len(tokens) < n:
        return set()
    hashes = set()
    for i in range(len(tokens) - n + 1):
        gram = " ".join(tokens[i : i + n])
        h = hashlib.md5(gram.encode()).hexdigest()
        hashes.add(h)
    if len(hashes) > k:
        hashes = set(list(sorted(hashes))[:k])
    return hashes


def similarity(code1: str, code2: str) -> float:
    tokens1 = _normalize_tokens(_tokenize(code1))
    tokens2 = _normalize_tokens(_tokenize(code2))
    fp1 = _n_gram_fingerprint(tokens1)
    fp2 = _n_gram_fingerprint(tokens2)
    if not fp1 or not fp2:
        return 0.0
    intersection = len(fp1 & fp2)
    union = len(fp1 | fp2)
    return round(intersection / max(union, 1) * 100, 1)


def _read_file_content(file_path: str) -> str:
    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()
    except FileNotFoundError:
        return ""
    except Exception:
        return ""


def check_submission(file_path: str, all_file_paths: List[str]) -> List[dict]:
    code = _read_file_content(file_path)
    if not code:
        return []

    results = []
    for other_path in all_file_paths:
        if other_path == file_path:
            continue
        other_code = _read_file_content(other_path)
        if not other_code:
            continue
        sim = similarity(code, other_code)
        if sim >= 60:
            results.append({
                "file": os.path.basename(other_path),
                "similarity": sim,
            })
    results.sort(key=lambda x: x["similarity"], reverse=True)
    return results[:5]


def get_all_submission_paths(db_paths: List[str]) -> List[str]:
    paths = []
    for p in db_paths:
        if os.path.exists(p):
            paths.append(p)
    return paths
