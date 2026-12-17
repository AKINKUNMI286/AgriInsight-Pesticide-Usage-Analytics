import pandas as pd
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Load both datasets
pesticides = pd.read_csv(
    os.path.join(BASE_DIR, "pesticides_cleaned.csv")
)

final_data = pd.read_csv(
    os.path.join(BASE_DIR, "final_analytical_dataset.csv")
)

print("\n========== CLEANED DATASET ==========")
print("Shape:", pesticides.shape)
print("Columns:", pesticides.columns.tolist())
print(pesticides.head())

print("\n========== FINAL ANALYTICAL DATASET ==========")
print("Shape:", final_data.shape)
print("Columns:", final_data.columns.tolist())
print(final_data.head())