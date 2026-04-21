#befor install libraries 'pip install pandas kafka-python matplotlib'

import pandas as pd
import matplotlib.pyplot as plt

# Загрузка объединенного датасета
merged_df = pd.read_json("merged_payments_customers.json", lines=True)

# Общая сумма всех платежей
total_payment_amount = merged_df['amount'].sum()
print("Total payment amount:", total_payment_amount)

# Средний платеж на одного клиента
avg_payment_per_customer = merged_df.groupby('customer_id')['amount'].mean().mean()
print("Average payment per customer:", avg_payment_per_customer)

# Распределение типов платежей (замена пустых значений на "unknown")
merged_df['payment_type'].fillna('unknown', inplace=True)
payment_type_counts = merged_df['payment_type'].value_counts()

# Визуализация распределения типов платежей
plt.figure(figsize=(6, 4))
payment_type_counts.plot(kind='bar', color=['blue', 'green', 'orange'])
plt.xlabel("Payment Type")
plt.ylabel("Count")
plt.title("Payment Type Distribution")
plt.xticks(rotation=0)
plt.show()

# Топ-5 клиентов по общей сумме платежей
top_5_customers = merged_df.groupby(['customer_id', 'first_name', 'last_name'])['amount'].sum().nlargest(5)
print("Top 5 customers by total payment:\n", top_5_customers)