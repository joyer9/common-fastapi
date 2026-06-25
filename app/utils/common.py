from typing import Any, Dict, List


def rows_to_columns(rows: List[Dict[str, Any]]) -> Dict[str, List[Any]]:
    """Row-Oriented → Column-Oriented 변환 (응답 직렬화용)"""
    if not rows:
        return {"columns": [], "values": []}
    columns = list(rows[0].keys())
    values = [[row.get(c) for c in columns] for row in rows]
    return {"columns": columns, "values": values}


def safe_int(value: Any, default: int = 0) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default
