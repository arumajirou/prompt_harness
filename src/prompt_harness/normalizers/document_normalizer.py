from __future__ import annotations

from prompt_harness.models import SourceRecord
from prompt_harness.normalizers.source_classifier import SourceClassifier


class DocumentNormalizer:
    """任意の辞書データをSourceRecordへ寄せる。"""

    def __init__(self):
        self.classifier = SourceClassifier()

    def normalize(self, data: dict) -> SourceRecord:
        url = str(data.get("url", ""))
        source_type = data.get("source_type") or self.classifier.classify(url)
        return SourceRecord.from_dict({**data, "source_type": source_type})
