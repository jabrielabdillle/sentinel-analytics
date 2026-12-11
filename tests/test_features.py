import pandas as pd
import numpy as np
from src.sentinel.features import build, FEATURES, partitions


def fixture():
    return pd.DataFrame([
        dict(source_id='a', occurred_at='2025-01-01T00:00:00Z', customer_id='c', terminal_id='t', amount_minor=100, is_fraud=1),
        dict(source_id='b', occurred_at='2025-01-01T00:00:00Z', customer_id='c', terminal_id='t', amount_minor=900, is_fraud=0),
        dict(source_id='c', occurred_at='2025-01-02T00:00:00Z', customer_id='c', terminal_id='t', amount_minor=200, is_fraud=0),
        dict(source_id='d', occurred_at='2025-01-10T00:00:00Z', customer_id='c', terminal_id='t', amount_minor=200, is_fraud=0),
    ])


def test_ties_and_expiry():
    _, x = build(fixture())
    assert list(x.customer_count_7d) == [0, 0, 2, 0]
    assert x.customer_mean_7d.iloc[2] == 5
    assert x.amount_ratio.iloc[2] == .4


def test_future_and_labels_do_not_change_features():
    f = fixture()
    _, x = build(f)
    f.loc[3, 'amount_minor'] = 99999
    f['is_fraud'] = 1 - f.is_fraud
    _, changed = build(f)
    np.testing.assert_array_equal(x.iloc[:3], changed.iloc[:3])
    assert not {'is_fraud', 'scenario', 'source_id'} & set(FEATURES)


def test_split_gaps():
    f = pd.DataFrame({'occurred_at': pd.date_range('2025-01-01', '2025-03-31', tz='UTC')})
    masks = partitions(f)
    assert not (masks['train'] & masks['validation']).any()
    assert sum(masks['train']) == 45
    assert sum(masks['validation']) == 14
    assert sum(masks['test']) == 17
