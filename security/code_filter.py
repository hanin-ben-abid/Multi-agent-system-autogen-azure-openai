import re

# Liste noire de patterns dangereux (accès système, réseau, suppression de fichiers)
FORBIDDEN_PATTERNS = [
    r"\bos\.system\b",
    r"\bsubprocess\b",
    r"\bshutil\.rmtree\b",
    r"\beval\(",
    r"\bexec\(",
    r"\bsocket\b",
    r"\brequests\b",
    r"\burllib\b",
    r"\bopen\([^)]*['\"]w",
    r"rm\s+-rf",
    r"del\s+/f",
    r"\bsys\.exit\b",
    r"__import__",
]


def code_est_dangereux(code: str) -> bool:
    """Retourne True si le code contient un pattern jugé dangereux."""
    for pattern in FORBIDDEN_PATTERNS:
        if re.search(pattern, code):
            return True
    return False
