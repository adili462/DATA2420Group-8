import numpy as np
import pandas as pd
from task2 import add_breathing_rates

DUP_COLUMNS = ['first_name', 'last_name', 'gender', 'age']


# ---------------- A. Duplicates ----------------

def find_duplicates(subjects):
    """
    Find the subjects that have the same first_name, last_name, gender and age.
    Prints a short report.
    :return: a list of lists of subject ids, one list for each duplicate group
    """
    for col in DUP_COLUMNS:
        if col not in subjects.columns:
            raise KeyError(col + ' column is missing')

    # keep=False marks every copy, not just the second one
    dups = subjects[subjects.duplicated(subset=DUP_COLUMNS, keep=False)]
    people = dups.drop_duplicates(subset=DUP_COLUMNS)    # one row per person

    groups = []
    for i in range(len(people)):
        person = people.iloc[i]
        same = dups[(dups['first_name'] == person['first_name']) &
                    (dups['last_name'] == person['last_name']) &
                    (dups['gender'] == person['gender']) &
                    (dups['age'] == person['age'])]
        ids = list(same['subject_id'])
        groups.append(ids)
        print("Subject " + " and ".join(ids) + " were duplicates.")

    if len(groups) == 0:
        print("No duplicate subjects were found.")
    return groups


def check_duplicate_rates(subjects, groups):
    """
    Check if the duplicate subjects also have the same breathing rate.
    :return: list of True/False, one for each group
    """
    results = []
    for ids in groups:
        rates = []
        for sid in ids:
            rates.append(subjects[subjects['subject_id'] == sid]['breathing_rate'].iloc[0])
        same = max(rates) == min(rates)
        results.append(same)
        if same:
            print(" and ".join(ids) + " also have the same breathing rate (" +
                  str(round(rates[0], 2)) + "), so they are true duplicates.")
        else:
            print(" and ".join(ids) + " have different breathing rates, so they are NOT true duplicates.")
    return results


def remove_duplicates(subjects):
    """
    Remove duplicate rows (keeps the first one).
    """
    df_clean = subjects.drop_duplicates(subset=DUP_COLUMNS)
    return df_clean


# ---------------- B. Queries ----------------

def appointment_durations(events):
    """
    Length of each appointment in minutes (check-out time minus check-in time).
    :return: DataFrame with appointment_id and duration_min
    """
    events['time'] = pd.to_datetime(events['time'], format='%m/%d/%Y %H:%M')

    # one row per appointment, one column for check-in and one for check-out
    times = events.pivot_table(index='appointment_id', columns='event',
                               values='time', aggfunc='first')
    times['duration_min'] = (times['check-out'] - times['check-in']).dt.total_seconds() / 60

    if (times['duration_min'] < 0).sum() > 0:
        raise ValueError('a check-out happened before its check-in')

    durations = times.reset_index()[['appointment_id', 'duration_min']]
    return durations


def build_appointment_table(appointments, durations, doctors, subjects):
    """
    Join appointments with their length, the doctor and hospital, and the subject info.
    """
    table = pd.merge(appointments, durations, on='appointment_id', how='left')
    table = pd.merge(table, doctors, left_on='attending_doctor_id', right_on='id', how='left')
    table = pd.merge(table, subjects, on='subject_id', how='left')
    return table


def hospital_efficiency(table):
    """
    Q1: average appointment length for each hospital, shortest first.
    """
    return table.groupby('hospital')['duration_min'].mean().sort_values()


def missing_appointments(subjects, appointments):
    """
    Q2: subjects that have no appointment.
    """
    check = pd.merge(subjects, appointments, on='subject_id', how='left', indicator=True)
    missing = check[check['_merge'] == 'left_only']
    return list(missing['subject_id'])


def doctor_time(table):
    """
    Q3: total time each doctor spent in appointments, biggest first.
    """
    return table.groupby('name')['duration_min'].sum().sort_values(ascending=False)


def correlations(table):
    """
    Q4: correlation of appointment length with age, and with gender.
    Gender is turned into a number: 1 = Male, 0 = Female.
    """
    table['is_male'] = 0
    table.loc[table['gender'] == 'Male', 'is_male'] = 1

    age_corr = table['age'].corr(table['duration_min'])
    gender_corr = table['is_male'].corr(table['duration_min'])
    return age_corr, gender_corr


def main():
    signals = np.load('breathing_signals.npy')
    subjects = pd.read_csv('subject_info.csv')
    subjects = add_breathing_rates(subjects, signals)
    appointments = pd.read_csv('appointments.csv')
    events = pd.read_csv('events.csv')
    doctors = pd.read_csv('doctors.csv')

    print("----- A. Duplicates -----")
    groups = find_duplicates(subjects)
    check_duplicate_rates(subjects, groups)
    df_clean = remove_duplicates(subjects)
    print("Rows before:", len(subjects), " Rows after:", len(df_clean))
    print()

    durations = appointment_durations(events)
    table = build_appointment_table(appointments, durations, doctors, df_clean)

    print("----- Q1. Average appointment length by hospital (minutes) -----")
    by_hospital = hospital_efficiency(table)
    print(by_hospital.round(1))
    print("Most efficient hospital:", by_hospital.index[0])
    print()

    print("----- Q2. Subjects missing appointment data -----")
    missing = missing_appointments(df_clean, appointments)
    print("Missing:", missing)
    print()

    print("----- Q3. Total appointment time by doctor (minutes) -----")
    by_doctor = doctor_time(table)
    print(by_doctor.round(1))
    print("Most time: ", by_doctor.index[0], "(" + str(round(by_doctor.iloc[0], 1)) + " minutes)")
    print("Least time:", by_doctor.index[-1], "(" + str(round(by_doctor.iloc[-1], 1)) + " minutes)")
    print()

    print("----- Q4. Correlations with appointment length -----")
    age_corr, gender_corr = correlations(table)
    print("Age and appointment length:   ", round(age_corr, 3))
    print("Gender (1 = Male) and length: ", round(gender_corr, 3))


if __name__ == "__main__":
    main()


# WRITTEN RESPONSE
# write your comments on the plot here
#
# A. SUBJ_011 and SUBJ_026 are both Alex Johnson, Female, 56, and they have the
#    exact same breathing rate (16.82), so they are true duplicates. I kept
#    SUBJ_011 and removed SUBJ_026 (99 subjects left).
# Q1. The 4077th Mobile Army Surgical Hospital is the most efficient, with the
#    shortest average appointment (about 57 minutes). County General is about
#    67 minutes and Seattle Grace is the slowest at about 72 minutes.
# Q2. Yes. SUBJ_011, SUBJ_050 and SUBJ_100 have no appointment data (SUBJ_026
#    also had none, but it was removed as a duplicate).
# Q3. Mark Sloan spent the most time in appointments (1290 minutes) and Abby
#    Lockhart spent the least (33 minutes).
# Q4. Both correlations are almost 0 (age: -0.009, gender: -0.044), so age and
#    gender are not useful for predicting how long an appointment will take.
