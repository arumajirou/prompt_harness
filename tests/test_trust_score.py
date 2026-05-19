from prompt_harness.models import SourceRecord
from prompt_harness.scoring.trust_score import TrustScorer


def test_trust_score_official_higher_than_reddit():
    policy = {"source_weights": {"official_docs": 1.0, "reddit_discussion": 0.35, "unknown": 0.2}}
    scorer = TrustScorer(policy)
    official = SourceRecord(title="a", url="https://example.com", source_type="official_docs")
    reddit = SourceRecord(title="b", url="https://reddit.com", source_type="reddit_discussion")
    assert scorer.score(official) > scorer.score(reddit)
