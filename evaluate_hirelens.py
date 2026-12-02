import pandas as pd

# Load the held-out test dataset
test_df = pd.read_csv("resume_job_test.csv")

print("Test dataset shape:", test_df.shape)
print("\nColumns:")
print(test_df.columns.tolist())

print("\nLabel distribution:")
print(test_df["label"].value_counts())

print("\nFirst example:")
print("Resume:", test_df.iloc[0]["resume_text"][:300])
print("\nJob description:")
print(test_df.iloc[0]["job_description_text"][:300])
print("\nActual label:", test_df.iloc[0]["label"])