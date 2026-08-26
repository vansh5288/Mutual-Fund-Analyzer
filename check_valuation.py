import pandas as pd

df = pd.read_excel('output/valuation_summary.xlsx')
print(f"Total companies in valuation_summary.xlsx: {len(df)}")
print(f"\nColumns: {list(df.columns)}")
print(f"\nFlag distribution:\n{df['flag'].value_counts()}")
print(f"\nFirst few rows:\n{df.head()}")

flags = pd.read_csv('output/valuation_flags.csv')
print(f"\nTotal companies in valuation_flags.csv: {len(flags)}")
