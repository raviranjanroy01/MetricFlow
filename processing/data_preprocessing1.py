import pandas as pd

df = pd.read_csv("test_data.csv")

total_records = df.shape[0]
print(f"Total records : {total_records}")

print(df.shape)
print(df.columns)