"""
NumPy Data Processing Script
Author: Example for Production-Level Data Processing

Demonstrates:
- Vectorized operations
- Broadcasting
- Array filtering
- Missing value handling
- Aggregations
"""

import numpy as np


def load_data():
    """
    Simulates loading numerical transaction data.
    Columns:
    0 -> transaction_id
    1 -> amount
    2 -> tax
    """
    data = np.array([
        [101, 5000, 500],
        [102, 7000, np.nan],
        [103, 4000, 400],
        [104, 10000, 1200],
        [105, np.nan, 300]
    ])
    return data


def clean_data(data):
    """
    Handles missing values using vectorized logic
    """
    amounts = data[:, 1]
    tax = data[:, 2]

    # Replace missing amounts with mean
    mean_amount = np.nanmean(amounts)
    data[:, 1] = np.where(np.isnan(amounts), mean_amount, amounts)

    # Replace missing tax with 0
    data[:, 2] = np.nan_to_num(tax)

    return data


def compute_net_amount(data):
    """
    Computes net_amount = amount - tax
    Uses broadcasting (no loops!)
    """
    net_amount = data[:, 1] - data[:, 2]
    return net_amount


def filter_high_value_transactions(data, threshold=5000):
    """
    Filters transactions above threshold
    """
    mask = data[:, 1] > threshold
    return data[mask]


def summarize(data, net_amount):
    """
    Aggregations and statistics
    """
    summary = {
        "total_transactions": data.shape[0],
        "total_amount": np.sum(data[:, 1]),
        "average_amount": np.mean(data[:, 1]),
        "total_net_amount": np.sum(net_amount),
        "max_transaction": np.max(data[:, 1])
    }
    return summary


def main():
    data = load_data()
    data = clean_data(data)

    net_amount = compute_net_amount(data)
    high_value = filter_high_value_transactions(data)

    summary = summarize(data, net_amount)

    print("Cleaned Data:\n", data)
    print("\nNet Amount:\n", net_amount)
    print("\nHigh Value Transactions:\n", high_value)
    print("\nSummary:\n", summary)


if __name__ == "__main__":
    main()