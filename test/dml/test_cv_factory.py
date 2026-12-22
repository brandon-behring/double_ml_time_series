"""Tests for the cv factory (thin wrapper over temporalcv splitters)."""

import numpy as np
import pytest
from temporalcv import (
    BlockedTimeSeriesCV,
    PurgedWalkForward,
    TimeSeriesCrossValidator,
)

from dml_ts.dml import create_time_series_cv

pytestmark = pytest.mark.tier1


class TestCreateTimeSeriesCV:
    def test_expanding(self) -> None:
        cv = create_time_series_cv("expanding", n_splits=3)
        assert isinstance(cv, TimeSeriesCrossValidator)
        assert cv.expanding is True

    def test_time_series_split(self) -> None:
        cv = create_time_series_cv("time_series_split", n_splits=3)
        assert isinstance(cv, TimeSeriesCrossValidator)
        assert cv.expanding is True

    @pytest.mark.parametrize("gap", [0, 2])
    def test_sliding(self, gap: int) -> None:
        """#119: before temporalcv 2.5.0, expanding=False returned expanding folds."""
        cv = create_time_series_cv("Sliding", n_splits=5, gap=gap)
        assert isinstance(cv, TimeSeriesCrossValidator)
        folds = list(cv.split(np.zeros((120, 1))))
        starts = [int(train[0]) for train, _ in folds]
        assert [len(train) for train, _ in folds] == [20 - gap] * 5
        assert all(a < b for a, b in zip(starts, starts[1:]))
        assert all(train[-1] + gap + 1 == test[0] for train, test in folds)

    def test_blocked(self) -> None:
        cv = create_time_series_cv("blocked", n_splits=3, block_size=10)
        assert isinstance(cv, BlockedTimeSeriesCV)

    def test_purged_is_forward_only(self) -> None:
        """The purged strategy returns the forward-only walk (PR-8 leakage
        fix: the retired splitter trained on observations after each test
        fold)."""
        cv = create_time_series_cv("purged", n_splits=3, purge_gap=5)
        assert isinstance(cv, PurgedWalkForward)
        X = np.zeros((200, 1))
        for train_idx, test_idx in cv.split(X):
            assert np.max(train_idx) + 5 < np.min(test_idx)

    def test_invalid_strategy(self) -> None:
        with pytest.raises(ValueError, match="Unknown strategy"):
            create_time_series_cv("nope")
