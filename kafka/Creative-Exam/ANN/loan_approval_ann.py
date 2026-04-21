# -----------------------------
# Import necessary libraries
# -----------------------------
import os

os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'  # Suppress oneDNN message
import numpy as np
import joblib
import tensorflow as tf
from tensorflow import keras
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, classification_report
import matplotlib.pyplot as plt


# -----------------------------
# Generate synthetic dataset for loan approval
# Features: Income (USD), Employment Status (0=Unemployed, 1=Employed), Credit Score (300-850), Loan Amount (USD)
# Target: Loan Approval (0=No, 1=Yes)
# -----------------------------
def generate_dataset(n_samples=1000):
    np.random.seed(42)
    income = np.random.normal(60000, 20000, n_samples)  # Income ~ N(60k, 20k)
    employment_status = np.random.choice([0, 1], n_samples, p=[0.3, 0.7])  # 70% employed
    credit_score = np.random.randint(300, 851, n_samples)  # Credit score between 300-850
    loan_amount = np.random.normal(20000, 10000, n_samples)  # Loan amount ~ N(20k, 10k)

    X = np.column_stack((income, employment_status, credit_score, loan_amount))
    y = ((employment_status == 1) & (credit_score > 600) & (loan_amount < income * 0.5)).astype(int)
    print("Debug: Dataset generated with shape", X.shape)
    return X, y


# -----------------------------
# Visualize dataset (2D projection)
# -----------------------------
def plot_dataset(X, y):
    plt.figure(figsize=(8, 6))
    plt.scatter(X[y == 0][:, 2], X[y == 0][:, 0], c='red', label='Not Approved', alpha=0.5)
    plt.scatter(X[y == 1][:, 2], X[y == 1][:, 0], c='green', label='Approved', alpha=0.5)
    plt.xlabel('Credit Score')
    plt.ylabel('Income (USD)')
    plt.title('Loan Approval Dataset (Credit Score vs. Income)')
    plt.legend()
    plt.grid(True)
    plt.show()
    print("Debug: Dataset visualization displayed")


# -----------------------------
# Train and evaluate ANN model
# -----------------------------
def train_ann_model(X, y):
    # Split and standardize data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    print("Debug: Data split and scaled")

    # Build ANN model
    model = keras.Sequential([
        keras.layers.Dense(16, activation='relu', input_shape=(4,)),  # Hidden Layer 1: 16 neurons
        keras.layers.Dense(8, activation='relu'),  # Hidden Layer 2: 8 neurons
        keras.layers.Dense(1, activation='sigmoid')  # Output Layer: 1 neuron for binary classification
    ])

    # Compile model
    model.compile(optimizer='adam',
                  loss='binary_crossentropy',
                  metrics=['accuracy'])
    print("Debug: Model compiled")

    # Train model
    model.fit(X_train_scaled, y_train, epochs=50, batch_size=32, verbose=0)
    print("Debug: Model training completed")

    # Evaluate model
    y_pred_prob = model.predict(X_test_scaled, verbose=0)
    y_pred = (y_pred_prob > 0.5).astype(int).flatten()
    accuracy = accuracy_score(y_test, y_pred)
    print(f"Model Accuracy: {accuracy:.2f}")
    print("\nClassification Report:\n", classification_report(y_test, y_pred))

    # Save model and scaler
    try:
        model.save('loan_approval_ann_model.keras')
        print("Debug: Model saved as 'loan_approval_ann_model.keras'")
    except Exception as e:
        print(f"Debug: Failed to save .keras model: {e}. Trying .h5 format...")
        model.save('loan_approval_ann_model.h5')
        print("Debug: Model saved as 'loan_approval_ann_model.h5'")
    joblib.dump(scaler, 'scaler.pkl')
    print("Debug: Scaler saved as 'scaler.pkl'")

    return model, scaler, X_test_scaled, y_test


# -----------------------------
# Predict loan approval for user input
# -----------------------------
def predict_loan_approval():
    model_file = 'loan_approval_ann_model.keras'
    try:
        model = keras.models.load_model(model_file)
        scaler = joblib.load('scaler.pkl')
        print("Debug: Loaded existing model and scaler")
    except (OSError, FileNotFoundError):
        print("Debug: Model or scaler files not found. Training new model...")
        model_file = 'loan_approval_ann_model.h5'  # Fallback to .h5 if .keras fails
        try:
            model = keras.models.load_model(model_file)
            scaler = joblib.load('scaler.pkl')
            print("Debug: Loaded existing .h5 model and scaler")
        except (OSError, FileNotFoundError):
            X, y = generate_dataset()
            plot_dataset(X, y)
            model, scaler, _, _ = train_ann_model(X, y)

    print("\n=== Loan Approval Predictor (Artificial Neural Network) ===")
    while True:
        try:
            print("\nEnter the following details:")
            income = float(input("Annual income (USD, e.g., 50000): "))
            employment = input("Employment status (employed/unemployed): ").strip().lower()
            employment_status = 1 if employment == 'employed' else 0
            credit_score = int(input("Credit score (300-850): "))
            loan_amount = float(input("Loan amount (USD, e.g., 15000): "))

            if credit_score < 300 or credit_score > 850:
                raise ValueError("Credit score must be between 300 and 850")
            if income <= 0 or loan_amount <= 0:
                raise ValueError("Income and loan amount must be positive")

            user_input = np.array([[income, employment_status, credit_score, loan_amount]])
            user_input_scaled = scaler.transform(user_input)
            prediction_prob = model.predict(user_input_scaled, verbose=0)
            prediction = 1 if prediction_prob[0][0] > 0.5 else 0
            result = "Approved" if prediction == 1 else "Not Approved"

            print(f"\nLoan Approval Prediction: {result}")

            cont = input("\nPredict another loan? (yes/no): ").strip().lower()
            if cont not in ['yes', 'y']:
                print("Exiting predictor. Goodbye!")
                break

        except ValueError as e:
            print(f"Input error: {e}. Please enter valid values.")
        except Exception as e:
            print(f"Unexpected error: {e}. Please try again.")


# -----------------------------
# Main execution
# -----------------------------
if __name__ == "__main__":
    print("Debug: Starting main execution")
    # Generate data and train model if not already saved
    model_file = 'loan_approval_ann_model.keras'
    try:
        model = keras.models.load_model(model_file)
        scaler = joblib.load('scaler.pkl')
        print("Debug: Found existing model and scaler files")
    except (OSError, FileNotFoundError, ValueError):
        print("Debug: No .keras model or scaler found. Trying .h5 model...")
        model_file = 'loan_approval_ann_model.h5'
        try:
            model = keras.models.load_model(model_file)
            scaler = joblib.load('scaler.pkl')
            print("Debug: Found existing .h5 model and scaler files")
        except (OSError, FileNotFoundError, ValueError):
            print("Debug: No model or scaler files found. Generating dataset and training model...")
            X, y = generate_dataset()
            plot_dataset(X, y)
            train_ann_model(X, y)

    # Run prediction interface
    print("Debug: Starting prediction interface")
    predict_loan_approval()