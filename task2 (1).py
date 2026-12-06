import numpy as np
import pandas as pd


def compute_breathing_rate(signal, fs=40):
    """
    Compute breathing rate (breaths per minute) from a single breathing signal.
    Uses NumPy only.

    Parameters:
        signal : 1D NumPy array
        fs     : sampling frequency (default = 40 Hz)

    Returns:
        breathing_rate : float (np.nan if there are fewer than 2 peaks)
    """
    # --- 0. Check the input -------------------------------------------
    if type(signal) != np.ndarray:
        raise TypeError("signal must be a NumPy array")
    if signal.ndim != 1:
        raise ValueError("signal must be 1D (one subject only)")
    if len(signal) < 3:
        raise ValueError("signal needs at least 3 samples to find a peak")

    # --- 1. Find local maxima -----------------------------------------
    # A point i is a maximum if:
    # signal[i] > signal[i-1] AND signal[i] > signal[i+1]
    middle = signal[1:-1]
    before = signal[:-2]
    after = signal[2:]
    is_peak = (middle > before) & (middle > after)     # boolean mask
    positions = np.arange(1, len(signal) - 1)           # index of each middle point
    peaks = positions[is_peak]

    # need at least 2 peaks to have one interval
    if len(peaks) < 2:
        return np.nan

    # --- 2. Compute intervals between consecutive peaks ---------------
    intervals = np.diff(peaks)

    # --- 3. Convert to seconds ----------------------------------------
    interval_seconds = intervals / fs

    # --- 4. Average breath duration -----------------------------------
    avg_duration = interval_seconds.mean()

    # --- 5. Convert to breaths per minute ------------------------------
    breathing_rate = 60 / avg_duration

    return breathing_rate


def add_breathing_rates(subjects, signals, fs=40):
    """
    Apply compute_breathing_rate to every subject (one column each)
    and store the result in a new column of the subject_info DataFrame.

    Parameters:
        subjects : subject_info DataFrame (row k = column k of signals)
        signals  : 2D NumPy array (samples x subjects)

    Returns:
        the subjects DataFrame with a new breathing_rate column
    """
    if signals.shape[1] != len(subjects):
        raise ValueError("number of signals does not match number of subjects")

    rates = []
    for k in range(signals.shape[1]):
        rates.append(compute_breathing_rate(signals[:, k], fs))

    subjects['breathing_rate'] = rates
    return subjects


if __name__ == "__main__":
    signals = np.load('breathing_signals.npy')
    subjects = pd.read_csv('subject_info.csv')
    subjects = add_breathing_rates(subjects, signals)
    print(subjects.head())
