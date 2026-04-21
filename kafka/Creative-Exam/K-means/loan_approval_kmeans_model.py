# -----------------------------
# Import necessary libraries
# -----------------------------
import numpy as np
import joblib
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import accuracy_score

# -----------------------------
# Generate synthetic dataset for loan approval
# Features: Income (USD), Employment Status (0=Unemployed, 1=Employed), Credit Score (300-850), Loan Amount (USD)
# Target: Loan Approval (0=No, 1=Yes) - used for evaluation and cluster mapping
# -----------------------------
np.random.seed(42)
n_samples = 1000

# Generate synthetic data
income = np.random.normal(60000, 20000, n_samples)  # Income ~ N(60k, 20k)
employment_status = np.random.choice([0, 1], n_samples, p=[0.3, 0.7])  # 70% employed
credit_score = np.random.randint(300, 851, n_samples)  # Credit score between 300-850
loan_amount = np.random.normal(20000, 10000, n_samples)  # Loan amount ~ N(20k, 10k)

# Create features matrix
X = np.column_stack((income, employment_status, credit_score, loan_amount))

# Generate target variable (for evaluation and cluster mapping)
# Approve if: employed, credit score > 600, and loan amount < 50% of income
y = ((employment_status == 1) & (credit_score > 600) & (loan_amount < income * 0.5)).astype(int)

# -----------------------------
# Split and standardize the data
# -----------------------------
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# -----------------------------
# Train K-Means Clustering model
# -----------------------------
kmeans = KMeans(n_clusters=2, random_state=42, n_init=10)
kmeans.fit(X_train_scaled)

# -----------------------------
# Map clusters to approval labels
# -----------------------------
# Compute mean credit score per cluster to decide which cluster represents "Approved"
cluster_labels = kmeans.predict(X_train_scaled)
cluster_means = [np.mean(X_train[cluster_labels == i, 2]) for i in range(2)]  # Mean credit score per cluster
approved_cluster = np.argmax(cluster_means)  # Cluster with higher credit score is "Approved" (1)
cluster_to_label = {approved_cluster: 1, 1 - approved_cluster: 0}  # Map clusters to 0/1 labels

# Evaluate on test set
y_pred_clusters = kmeans.predict(X_test_scaled)
y_pred = np.array([cluster_to_label[cluster] for cluster in y_pred_clusters])
accuracy = accuracy_score(y_test, y_pred)
print(f"Model Accuracy: {accuracy:.2f}")

# -----------------------------
# Save the model, scaler, and cluster mapping
# -----------------------------
joblib.dump(kmeans, 'loan_approval_kmeans_model.pkl')
joblib.dump(scaler, 'scaler.pkl')
joblib.dump(cluster_to_label, 'cluster_to_label.pkl')
print(
    "Model, scaler, and cluster mapping saved as 'loan_approval_kmeans_model.pkl', 'scaler.pkl', and 'cluster_to_label.pkl'")


# -----------------------------
# User interaction for prediction
# -----------------------------
def predict_loan_approval():
    model = joblib.load('loan_approval_kmeans_model.pkl')
    scaler = joblib.load('scaler.pkl')
    cluster_to_label = joblib.load('cluster_to_label.pkl')

    print("\nLoan Approval Predictor (K-Means Clustering)")
    while True:
        try:
            # Collect user input
            income = float(input("Enter annual income (USD, e.g., 50000): "))
            employment = input("Employment status (employed/unemployed): ").strip().lower()
            employment_status = 1 if employment == 'employed' else 0
            credit_score = int(input("Enter credit score (300-850): "))
            loan_amount = float(input("Enter loan amount (USD, e.g., 15000): "))

            # Validate inputs
            if credit_score < 300 or credit_score > 850:
                raise ValueError("Credit score must be between 300 and 850")
            if income <= 0 or loan_amount <= 0:
                raise ValueError("Income and loan amount must be positive")

            # Prepare input for prediction
            user_input = np.array([[income, employment_status, credit_score, loan_amount]])
            user_input_scaled = scaler.transform(user_input)

            # Predict cluster and map to label
            cluster = model.predict(user_input_scaled)[0]
            prediction = cluster_to_label[cluster]
            result = "Approved" if prediction == 1 else "Not Approved"

            print(f"\nLoan Approval Prediction: {result}")

            # Ask if user wants to continue
            cont = input("\nPredict another loan? (yes/no): ").strip().lower()
            if cont not in ['yes', 'y']:
                print("Goodbye")
                break

        except ValueError as e:
            print(f"Error: {e}. Please try again.")
        except Exception as e:
            print(f"Unexpected error: {e}. Please try again.")


# -----------------------------
# Run the prediction interface
# -----------------------------
if __name__ == "__main__":
    predict_loan_approval()