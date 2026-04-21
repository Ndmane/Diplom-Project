import pandas as pd

# Load datasets
payment_file = "DataSets/payment.csv"
customer_file = "DataSets/customer.csv"

payment_df = pd.read_csv(payment_file)
customer_df = pd.read_csv(customer_file)

# Merge datasets on customer_id
merged_df = pd.merge(payment_df, customer_df[['customer_id', 'first_name', 'last_name', 'address_id']],
                     on='customer_id', how='inner')

# Save merged dataset as JSON
merged_json_file = "merged_payments_customers.json"
merged_df.to_json(merged_json_file, orient="records", indent=4)

print("Merging completed. File saved as", merged_json_file)