import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


def load_data():
    """
    Load the breathing signals and the subject info table.
    :return: signals (1000 x 100 array) and subjects DataFrame
    """
    signals = np.load('breathing_signals.npy')
    subjects = pd.read_csv('subject_info.csv')
    return signals, subjects


def make_time_vector(n_samples=1000, fs=40):
    """
    Time in seconds for each sample: 0/40, 1/40, 2/40, ...
    """
    return np.arange(n_samples) / fs


def pick_random_subjects(n=3, seed=42):
    """
    Pick n different subjects at random (seed so the result is the same every run).
    """
    np.random.seed(seed)
    order = np.random.permutation(100)    # shuffle 0..99
    return order[:n]                      # first n = n different subjects


def plot_breathing_signals(signals, subjects, picked):
    """
    Figure 1: 3 x 1 subplots, one breathing signal in each.
    """
    t = make_time_vector(signals.shape[0])
    colors = ['tab:blue', 'tab:red', 'tab:green']

    fig, axs = plt.subplots(nrows=3, ncols=1, figsize=(10, 9))
    for row in range(3):
        k = picked[row]
        subject_id = subjects['subject_id'][k]
        age = subjects['age'][k]
        axs[row].plot(t, signals[:, k], color=colors[row], linewidth=2)
        axs[row].set_title(subject_id + ' — Age ' + str(age), fontsize=15)
        axs[row].set_xlabel('Time (s)', fontsize=13)
        axs[row].set_ylabel('Breathing signal', fontsize=13)
    plt.tight_layout()
    return fig, axs


def plot_age_distribution(subjects):
    """
    Figure 2: 1 x 3 subplots, the ages shown three different ways.
    """
    ages = subjects['age']

    fig, axs = plt.subplots(nrows=1, ncols=3, figsize=(15, 5))

    # line plot: age vs subject index
    axs[0].plot(range(len(ages)), ages, color='tab:blue', linewidth=1.5)
    axs[0].set_title('Age Distribution — Line Plot', fontsize=14)
    axs[0].set_xlabel('Subject index', fontsize=12)
    axs[0].set_ylabel('Age (years)', fontsize=12)

    # boxplot
    axs[1].boxplot(ages)
    axs[1].set_title('Age Distribution — Boxplot', fontsize=14)
    axs[1].set_xlabel('All subjects', fontsize=12)
    axs[1].set_ylabel('Age (years)', fontsize=12)

    # histogram
    axs[2].hist(ages, bins=10, color='tab:green', edgecolor='black')
    axs[2].set_title('Age Distribution — Histogram', fontsize=14)
    axs[2].set_xlabel('Age (years)', fontsize=12)
    axs[2].set_ylabel('Number of subjects', fontsize=12)

    plt.tight_layout()
    return fig, axs


if __name__ == "__main__":
    signals, subjects = load_data()
    picked = pick_random_subjects()
    plot_breathing_signals(signals, subjects, picked)
    plot_age_distribution(subjects)
    plt.show()


# WRITTEN RESPONSE
# write your analysis of the age distribution plots here
#
# The histogram shows the age distribution best because it groups the ages
# into ranges and shows how many subjects are in each one, so you can see the
# shape right away. The ages go from 5 to 70, and the most common group is
# about 57 to 64 (18 subjects), with another bump of kids around 5 to 11, and
# fewer people in their 30s and 40s. The boxplot shows the median (43) and the
# spread but hides that shape, and the line plot just follows the subject
# order, which has nothing to do with age, so it looks random and is hard to read.
