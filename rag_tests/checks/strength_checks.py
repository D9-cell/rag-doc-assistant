from typing import Dict, Any
from rag_tests.config import MIN_ANSWER_LENGTH, DOMAIN_KEYWORDS, MIN_DOMAIN_KEYWORDS


class StrengthCheckResult:
    def __init__(self, test_id: str, query: str, passed: bool, message: str, score: float, answer: str = ""):
        self.test_id = test_id
        self.query = query
        self.passed = passed
        self.message = message
        self.score = score
        self.answer = answer


def check_answer_strength(test_id: str, query: str, response: Dict[str, Any]) -> StrengthCheckResult:
    """Check answer strength using heuristics."""
    
    answer = response.get("answer", "")
    sources = response.get("sources", [])
    confidence = response.get("confidence", 0.0)
    
    if not answer:
        return StrengthCheckResult(
            test_id=test_id,
            query=query,
            passed=False,
            message="Empty answer",
            score=0.0,
            answer=answer
        )
    
    answer_lower = answer.lower()
    score = 0.0
    details = []
    
    # 1. Length check (20%)
    if len(answer) >= MIN_ANSWER_LENGTH:
        score += 0.2
        details.append(f"Length OK ({len(answer)} chars)")
    else:
        details.append(f"Too short ({len(answer)} chars < {MIN_ANSWER_LENGTH})")
    
    # 2. Domain keyword presence (30%)
    domain_matches = sum(1 for keyword in DOMAIN_KEYWORDS if keyword.lower() in answer_lower)
    if domain_matches >= MIN_DOMAIN_KEYWORDS:
        score += 0.3
        details.append(f"Domain keywords: {domain_matches}")
    else:
        details.append(f"Few domain keywords: {domain_matches}")
    
    # 3. Sources/citations (20%)
    if sources and len(sources) > 0:
        score += 0.2
        details.append(f"Sources: {len(sources)}")
    else:
        details.append("No sources")
    
    # 4. Confidence score (15%)
    if confidence >= 0.5:
        score += 0.15
        details.append(f"Confidence: {confidence:.2f}")
    else:
        details.append(f"Low confidence: {confidence:.2f}")
    
    # 5. Not vague (15%)
    vague_phrases = [
        "i don't know",
        "i'm not sure",
        "maybe",
        "possibly",
        "unclear",
        "uncertain"
    ]
    is_vague = any(phrase in answer_lower for phrase in vague_phrases)
    if not is_vague:
        score += 0.15
        details.append("Not vague")
    else:
        details.append("Contains vague language")
    
    # Passed if score >= threshold
    passed = score >= 0.5
    message = f"Score: {score:.2f} | " + " | ".join(details)
    
    return StrengthCheckResult(
        test_id=test_id,
        query=query,
        passed=passed,
        message=message,
        score=score,
        answer=answer
    )
