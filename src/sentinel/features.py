"""Event-time features: tied events share strictly earlier history."""
from collections import defaultdict, deque
from itertools import groupby
import numpy as np
import pandas as pd

FEATURES = ['amount', 'hour_sin', 'hour_cos', 'customer_count_7d', 'customer_mean_7d', 'amount_ratio', 'terminal_count_7d']


def build(frame):
    frame = frame.copy()
    frame['occurred_at'] = pd.to_datetime(frame.occurred_at, utc=True)
    frame = frame.sort_values(['occurred_at', 'source_id']).reset_index(drop=True)
    customers, terminals = defaultdict(deque), defaultdict(deque)
    sums = defaultdict(int)
    values = []
    for timestamp, rows in groupby(frame.itertuples(), key=lambda r: r.occurred_at):
        batch = list(rows)
        cutoff = timestamp - pd.Timedelta(days=7)
        for row in batch:
            customer, terminal = customers[row.customer_id], terminals[row.terminal_id]
            while customer and customer[0][0] < cutoff:
                sums[row.customer_id] -= customer.popleft()[1]
            while terminal and terminal[0] < cutoff:
                terminal.popleft()
            mean = sums[row.customer_id] / len(customer) / 100 if customer else 0
            amount = row.amount_minor / 100
            hour = timestamp.hour + timestamp.minute / 60
            values.append([amount, np.sin(hour * np.pi / 12), np.cos(hour * np.pi / 12), len(customer), mean, amount / mean if mean else 1, len(terminal)])
        for row in batch:
            customers[row.customer_id].append((timestamp, row.amount_minor))
            sums[row.customer_id] += row.amount_minor
            terminals[row.terminal_id].append(timestamp)
    return frame, pd.DataFrame(values, columns=FEATURES)


def partitions(frame):
    # Fixed before model fitting. Seven-day gaps respect simulated label delay.
    dates = pd.to_datetime(frame.occurred_at, utc=True)
    return {
        'train': dates < '2025-02-15',
        'validation': (dates >= '2025-02-22') & (dates < '2025-03-08'),
        'test': dates >= '2025-03-15',
    }
