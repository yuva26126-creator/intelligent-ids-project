
import pandas as pd
import numpy as np
import os

def load_dataset(file_path):

    data = pd.read_csv(file_path)

    data.columns = data.columns.str.strip()

    data.replace([np.inf, -np.inf], np.nan, inplace=True)

    data.dropna(inplace=True)

    data.drop_duplicates(inplace=True)

    return data


if __name__ == "__main__":

    print("IDS Dataset Preprocessing Started")

    file_path = "dataset/MachineLearningCSV (1)/MachineLearningCVE/Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv"

    if not os.path.exists(file_path):
        print("Dataset file not found!")
    else:

        data = load_dataset(file_path)

        print("Dataset Shape:", data.shape)

        print("\nColumn Names:")
        print(data.columns.tolist())

        if "Label" in data.columns:

            print("\nAttack Labels:")
            print(data["Label"].value_counts())

            data.to_csv("processed_ids.csv", index=False)

            print("\nDataset Saved Successfully")

        else:
            print("Label column not found!")

        print("\nPreprocessing Completed")
