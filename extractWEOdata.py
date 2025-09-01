import pandas as pd
# Load the Excel file
input_file = "weodata.xls"   # replace with your file name
output_file = "cleaned_output.xlsx"  # save as modern xlsx

# Load as tab-delimited text (WEO files are usually TSV with .xls extension)
df = pd.read_csv(input_file, sep="\t", header=0, encoding="utf-16-le")

# Filter rows
valid_codes = ["LP", "PPPSH", "NGDPD"]
filtered_df = df[df["WEO Subject Code"].isin(valid_codes)]
filtered_df = filtered_df.drop(columns=["Country/Series-specific Notes"])
filtered_df = filtered_df.drop(columns=["Scale"])
filtered_df = filtered_df.drop(columns=["Subject Notes"])
filtered_df = filtered_df.drop(columns=["Units"])
filtered_df = filtered_df.drop(columns=["Subject Descriptor"])
filtered_df.to_excel(output_file, index=False)

print(f"Cleaned file saved as {output_file}")