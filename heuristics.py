import re
from typing import Dict, List, Tuple, Any

from taxonomy import REPLACEABLE_SIGNALS, MULTIPLIER_SIGNALS

STOP_WORDS = {
    '的', '了', '是', '在', '和', '与', '或', '也', '都', '但', '而', '且', '就',
    '把', '被', '让', '使', '从', '到', '对', '为', '以', '于', '中', '上', '下',
    '来', '去', '做', '有', '没', '不', '可以', '需要', '一些', '这', '那', '我',
    '你', '他', '她', '它', '我们', '你们', '他们', '这个', '那个', '一个', '这些',
    '那些', '通过', '进行', '同时', '主要', '负责', '一直', '最近', '正在', '已经',
    '还', '很', '非常', '比较', '各种', '相关', '包括', '以及', '等',
}


def _tokenize(text: str) -> List[str]:
    text_lower = text.lower()
    # Split on common delimiters and whitespace
    tokens = re.split(r'[\s，。；：、！？,.;:!?\n]+', text_lower)
    return [t.strip() for t in tokens if t.strip() and t not in STOP_WORDS]


def _scan_signals(
    text_lower: str,
    signals: Dict[str, float],
) -> List[Tuple[str, float, str]]:
    hits = []
    seen = set()
    for phrase, weight in signals.items():
        phrase_lower = phrase.lower()
        if phrase_lower in text_lower and phrase_lower not in seen:
            # Find surrounding snippet (up to 20 chars either side)
            idx = text_lower.find(phrase_lower)
            start = max(0, idx - 10)
            end = min(len(text_lower), idx + len(phrase_lower) + 10)
            snippet = text_lower[start:end]
            hits.append((phrase, weight, snippet))
            seen.add(phrase_lower)
    return hits


def _segment_text(text: str) -> List[str]:
    parts = re.split(r'[，。；,;.！!？?\n]+', text)
    return [p.strip() for p in parts if p.strip()]


def _score_segment(segment: str) -> Tuple[float, float]:
    seg_lower = segment.lower()
    rep_weights = [w for p, w in REPLACEABLE_SIGNALS.items() if p.lower() in seg_lower]
    mul_weights = [w for p, w in MULTIPLIER_SIGNALS.items() if p.lower() in seg_lower]
    rep = sum(rep_weights) / len(rep_weights) if rep_weights else 0.0
    mul = sum(mul_weights) / len(mul_weights) if mul_weights else 0.0
    return rep, mul


def _classify_segment(rep: float, mul: float) -> str:
    if rep >= 0.5 and mul >= 0.5:
        return 'mixed'
    if rep >= 0.5:
        return 'replaceable'
    if mul >= 0.5:
        return 'multiplier'
    return 'neutral'


def _clamp(value: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, value))


def analyze(text: str) -> Dict[str, Any]:
    text_lower = text.lower()

    replaceable_hits = _scan_signals(text_lower, REPLACEABLE_SIGNALS)
    multiplier_hits = _scan_signals(text_lower, MULTIPLIER_SIGNALS)

    rep_weights = [w for _, w, _ in replaceable_hits]
    mul_weights = [w for _, w, _ in multiplier_hits]

    overall_replacement = sum(rep_weights) / len(rep_weights) if rep_weights else 0.1
    overall_multiplier = sum(mul_weights) / len(mul_weights) if mul_weights else 0.2

    raw_edge = (overall_multiplier - overall_replacement * 0.5) * (
        1 + len(multiplier_hits) * 0.05
    )
    multiplier_edge = _clamp(raw_edge)

    if multiplier_edge < 0.3:
        risk_level = 'HIGH'
    elif multiplier_edge <= 0.6:
        risk_level = 'MEDIUM'
    else:
        risk_level = 'LOW'

    raw_segments = _segment_text(text)
    segments = []
    for seg in raw_segments:
        rep, mul = _score_segment(seg)
        segments.append({
            'text': seg,
            'replacement': rep,
            'multiplier': mul,
            'type': _classify_segment(rep, mul),
        })

    return {
        'segments': segments,
        'overall_replacement': overall_replacement,
        'overall_multiplier': overall_multiplier,
        'multiplier_edge': multiplier_edge,
        'replaceable_hits': [(w, s) for w, s, _ in replaceable_hits],
        'multiplier_hits': [(w, s) for w, s, _ in multiplier_hits],
        'risk_level': risk_level,
    }
