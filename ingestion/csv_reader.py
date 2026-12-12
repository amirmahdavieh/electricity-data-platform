import csv


def read_csv(file_path):

    rows = []

    with open(file_path, "r", encoding="utf-8-sig", newline="") as file:

        reader = csv.DictReader(file, delimiter=";")    # Use column headers as dictionary keys

        for row in reader:
            rows.append(row)

    return rows

