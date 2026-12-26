"""Sequential processing pipeline for financial transactions."""

from __future__ import annotations

from collections.abc import Callable, Iterable, Iterator

from financecli.factories import create_pipeline

Transaction = dict[str, object]
TransactionFilter = Callable[[Transaction], bool]


class FinancePipeline:
    """Apply a sequence of transaction filters."""

    def __init__(self, filters: Iterable[TransactionFilter] | None = None) -> None:
        self._filters = list(filters or [])
        if not all(callable(item) for item in self._filters):
            raise TypeError("Все фильтры должны быть вызываемыми объектами")

    def process(
        self, transactions: Iterable[Transaction] | object
    ) -> list[Transaction]:
        """Run all filters in order and return matching transaction dictionaries."""
        source = getattr(transactions, "transactions", transactions)
        if not hasattr(source, "__iter__"):
            raise TypeError("На вход конвейера должен поступить список операций")
        return create_pipeline(self._filters)(source)  # type: ignore[arg-type]

    def __call__(
        self, transactions: Iterable[Transaction] | object
    ) -> list[Transaction]:
        """Allow the pipeline object to be called like a function."""
        return self.process(transactions)

    def __len__(self) -> int:
        """Return the number of filters in the pipeline."""
        return len(self._filters)

    def __iter__(self) -> Iterator[TransactionFilter]:
        """Iterate over pipeline filters."""
        return iter(self._filters)
