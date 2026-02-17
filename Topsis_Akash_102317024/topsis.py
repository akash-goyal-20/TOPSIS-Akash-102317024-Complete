import numpy as np
import pandas as pd
import sys
import os


def topsis(input_file, weights, impacts, result_file):
    """
    Perform TOPSIS analysis.

    Parameters:
    -----------
    input_file : str
        Path to the input CSV file (first column = alternative names, remaining = criteria values)
    weights    : str
        Comma-separated weights e.g. "1,1,2,1"
    impacts    : str
        Comma-separated impacts e.g. "+,+,-,+"
    result_file: str
        Path to the output CSV file
    """

    # ---------- input validation ----------
    if not os.path.exists(input_file):
        raise FileNotFoundError(f"Input file '{input_file}' not found.")

    df = pd.read_csv(input_file)

    if df.shape[1] < 3:
        raise ValueError("Input file must have at least 3 columns (1 name column + 2 criteria).")

    # Parse weights and impacts
    try:
        w = [float(x) for x in str(weights).split(",")]
    except ValueError:
        raise ValueError("Weights must be numeric values separated by commas.")

    imp = [x.strip() for x in str(impacts).split(",")]

    num_criteria = df.shape[1] - 1

    if len(w) != num_criteria:
        raise ValueError(
            f"Number of weights ({len(w)}) must match number of criteria columns ({num_criteria})."
        )
    if len(imp) != num_criteria:
        raise ValueError(
            f"Number of impacts ({len(imp)}) must match number of criteria columns ({num_criteria})."
        )
    for i in imp:
        if i not in ("+", "-"):
            raise ValueError("Impacts must be '+' or '-' only.")

    # Check all criteria columns are numeric
    try:
        matrix = df.iloc[:, 1:].values.astype(float)
    except ValueError:
        raise ValueError("All criteria columns must contain numeric values only.")

    # ---------- TOPSIS algorithm ----------

    # Step 1: Normalise the decision matrix
    norm = matrix / np.sqrt((matrix ** 2).sum(axis=0))

    # Step 2: Weighted normalised matrix
    w_arr = np.array(w)
    w_norm = w_arr / w_arr.sum()          # normalise weights so they sum to 1
    weighted = norm * w_norm

    # Step 3: Ideal best and ideal worst
    ideal_best = np.zeros(num_criteria)
    ideal_worst = np.zeros(num_criteria)

    for j in range(num_criteria):
        if imp[j] == "+":
            ideal_best[j] = weighted[:, j].max()
            ideal_worst[j] = weighted[:, j].min()
        else:
            ideal_best[j] = weighted[:, j].min()
            ideal_worst[j] = weighted[:, j].max()

    # Step 4: Euclidean distances
    dist_best = np.sqrt(((weighted - ideal_best) ** 2).sum(axis=1))
    dist_worst = np.sqrt(((weighted - ideal_worst) ** 2).sum(axis=1))

    # Step 5: Performance score (Topsis Score)
    score = dist_worst / (dist_best + dist_worst)

    # Step 6: Rank (highest score = rank 1)
    rank = score.argsort()[::-1].argsort() + 1

    # ---------- Save results ----------
    df["Topsis Score"] = np.round(score, 4)
    df["Rank"] = rank

    df.to_csv(result_file, index=False)
    print(f"Results saved to '{result_file}'")
    return df
