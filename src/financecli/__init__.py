"""Finance CLI package."""

__version__ = "1.0.0"

from financecli.analyzers.finance_tracker import FinanceTracker
from financecli.pipeline.processor import FinancePipeline

__all__ = ["FinanceTracker", "FinancePipeline", "__version__"]
