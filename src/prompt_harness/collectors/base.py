from __future__ import annotations

from abc import ABC, abstractmethod

from prompt_harness.models import SourceRecord


class BaseCollector(ABC):
    """外部ソース収集処理の抽象クラス。"""

    @abstractmethod
    def collect(self, query: str | None = None, limit: int = 10) -> list[SourceRecord]:
        raise NotImplementedError
