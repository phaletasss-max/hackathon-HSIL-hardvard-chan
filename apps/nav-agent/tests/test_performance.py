import pytest
from performance import percentile, measure

def test_nearest_rank_percentile():
    assert percentile(list(range(1,101)),.95)==95
    assert percentile([4,2,1],1)==4
    with pytest.raises(ValueError):
        percentile([], .95)

def test_only_local_server():
    for bad in ("https://example.org","http://127.0.0.1:8765/path","http://localhost:8765"):
        with pytest.raises(ValueError):
            measure(bad)

def test_sample_count_validation():
    with pytest.raises(ValueError):
        measure(repeats=2)
