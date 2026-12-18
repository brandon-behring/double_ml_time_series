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

    def test_sliding_is_refused(self) -> None:
        """#119: temporalcv's expanding=False does not slide, so the factory
        refuses "sliding" rather than return expanding folds under that name."""
        with pytest.raises(NotImplementedError, match=r"does not slide.*temporalcv#62"):
            create_time_series_cv("sliding", n_splits=3)

    def test_sliding_is_refused_whatever_the_case(self) -> None:
        with pytest.raises(NotImplementedError, match="temporalcv#62"):
            create_time_series_cv("Sliding", n_splits=3)

    def test_upstream_expanding_false_still_does_not_slide(self) -> None:
        """Tripwire for #119. It fails once temporalcv's expanding=False moves
        the training start: then "sliding" can be restored, with a test that
        the training length stays fixed and the start increases."""
        cv = TimeSeriesCrossValidator(n_splits=5, expanding=False)
        X = np.zeros((120, 1))
        starts = [int(train_idx[0]) for train_idx, _ in cv.split(X)]
        lengths = [len(train_idx) for train_idx, _ in cv.split(X)]
        assert starts == [0] * 5, (
            "temporalcv#62 looks fixed (the training start moves): "
            "restore the 'sliding' strategy in create_time_series_cv (#119)"
        )
        assert lengths == sorted(lengths) and lengths[0] < lengths[-1]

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

    def test_invalid_strategy_lists_only_working_strategies(self) -> None:
        with pytest.raises(ValueError) as info:
            create_time_series_cv("nope")
        assert "sliding" not in str(info.value)
