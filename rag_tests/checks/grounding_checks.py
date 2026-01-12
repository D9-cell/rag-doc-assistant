from typing import Dict, Any, List
import re
from rag_tests.config import DOMAIN_KEYWORDS


class GroundingCheckResult:
    def __init__(self, test_id: str, query: str, passed: bool, message: str, answer: str = "", score: float = 0.0):
        self.test_id = test_id
        self.query = query
        self.passed = passed
        self.message = message
        self.answer = answer
        self.score = score


def check_grounding(test_id: str, query: str, response: Dict[str, Any], expected_keywords: List[str]) -> GroundingCheckResult:
    """Check if answer is grounded in domain knowledge."""
    
    answer = response.get("answer", "")
    sources = response.get("sources", [])
    
    if not answer:
        return GroundingCheckResult(
            test_id=test_id,
            query=query,
            passed=False,
            message="Empty answer received",
            answer=answer,
            score=0.0
        )
    
    # Check for hallucination indicators
    hallucination_phrases = [
        "i don't know",
        "i cannot answer",
        "no information available",
        "unable to determine",
        "insufficient data"
    ]
    
    answer_lower = answer.lower()
    is_hallucination_indicator = any(phrase in answer_lower for phrase in hallucination_phrases)
    
    # Check for expected keywords (flexible matching)
    keyword_matches = 0
    for keyword in expected_keywords:
        keyword_lower = keyword.lower()
        # Direct match
        if keyword_lower in answer_lower:
            keyword_matches += 1
        # Partial/paraphrased match for numbers and amounts
        elif keyword.replace('.', '').replace(',', '').isdigit():
            # Extract numbers from answer and check if keyword number appears
            import re
            answer_numbers = re.findall(r'\d+\.?\d*', answer)
            if keyword.replace('.', '').replace(',', '') in [n.replace('.', '') for n in answer_numbers]:
                keyword_matches += 1
        # Flexible match for book titles (partial match)
        elif len(keyword) > 5:  # Only for longer keywords like titles
            words = keyword_lower.split()
            if len(words) > 1 and any(word in answer_lower for word in words if len(word) > 3):
                keyword_matches += 0.5  # Partial credit
    
    # Check for domain keywords
    domain_matches = 0
    for keyword in DOMAIN_KEYWORDS:
        if keyword.lower() in answer_lower:
            domain_matches += 1
    
    # Check for sources/citations
    has_sources = len(sources) > 0
    
    # Calculate grounding score
    score = 0.0
    if keyword_matches > 0:
        score += 0.4 * min(keyword_matches / max(len(expected_keywords), 1), 1.0)
    if domain_matches > 0:
        score += 0.3
    if has_sources:
        score += 0.2
    if not is_hallucination_indicator:
        score += 0.1
    
    # More lenient passing criteria for data-driven tests
    passed = (score >= 0.4 and keyword_matches >= 0.5) or (score >= 0.5)
    
    message = f"Score: {score:.2f}, Keywords: {keyword_matches}/{len(expected_keywords)}, Domain: {domain_matches}, Sources: {len(sources)}"
    
    return GroundingCheckResult(
        test_id=test_id,
        query=query,
        passed=passed,
        message=message,
        answer=answer,
        score=score
    )
