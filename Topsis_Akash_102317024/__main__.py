import sys
from Topsis_Akash_102317024.topsis import topsis


def main():
    if len(sys.argv) != 5:
        print(
            "Usage: topsis <InputDataFile> <Weights> <Impacts> <ResultFileName>\n"
            "Example: topsis data.csv \"1,1,2,1\" \"+,+,-,+\" result.csv"
        )
        sys.exit(1)

    _, input_file, weights, impacts, result_file = sys.argv

    try:
        df = topsis(input_file, weights, impacts, result_file)
        print(df.to_string(index=False))
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
