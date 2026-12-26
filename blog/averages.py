"""Averages for the stats page, worked out with NumPy."""
import numpy as np


def average_views(views):
    # The average number of views.
    return np.float(np.mean(views))


def load_counts(path):
    # Load the saved counts.
    return np.load(path, allow_pickle=True)
