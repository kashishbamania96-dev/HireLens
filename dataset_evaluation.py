
from datasets import load_dataset
import pandas as pd

# Load the public resume-job matching dataset
ds = load_dataset("cnamuangtoun/resume-job-description-fit")

print("Dataset information:")
print(ds)

# Inspect the training split
train_df = ds["train"].to_pandas()

print("\nColumn names:")
print(train_df.columns.tolist())

print("\nFirst five examples:")
print(train_df.head())

print("\nLabel distribution:")
print(train_df["label"].value_counts(dropna=False))

print("\nMissing values:")
print(train_df.isnull().sum())

# Save local inspection copies
train_df.to_csv("resume_job_train.csv", index=False)

if "test" in ds:
    test_df = ds["test"].to_pandas()
    test_df.to_csv("resume_job_test.csv", index=False)
    print("\nTest split shape:", test_df.shape)

print("\nDataset inspection completed.")
