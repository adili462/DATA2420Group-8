import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from task2 import add_breathing_rates


def plot_age_vs_rate(subjects):
    """
    Scatter plot: age on the x-axis, breathing rate on the y-axis.
    :param subjects: subject_info DataFrame with a breathing_rate column
    """
    if 'breathing_rate' not in subjects.columns:
        raise KeyError('breathing_rate column is missing, run add_breathing_rates first')

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.scatter(subjects['age'], subjects['breathing_rate'], color='tab:purple', s=30)
    ax.set_title('Breathing Rate vs Age', fontsize=14)
    ax.set_xlabel('Age (years)', fontsize=12)
    ax.set_ylabel('Breathing rate (breaths per minute)', fontsize=12)
    plt.tight_layout()
    return fig, ax


if __name__ == "__main__":
    signals = np.load('breathing_signals.npy')
    subjects = pd.read_csv('subject_info.csv')
    subjects = add_breathing_rates(subjects, signals)
    plot_age_vs_rate(subjects)
    print("Correlation between age and breathing rate:",
          round(subjects['age'].corr(subjects['breathing_rate']), 4))
    plt.show()


# WRITTEN RESPONSE
# write your comments on the plot here
#
# There is a very clear trend: breathing rate goes down as age goes up. The
# youngest subjects (around 5 years old) breathe about 27 times a minute, and
# the oldest (around 70) breathe about 14 times a minute. The points make
# almost a perfect straight line going down, and the correlation is about
# -1.0, so the breathing rate drops by about 0.2 breaths per minute for every
# year of age.
