# -----------------------------
# Import necessary libraries
# -----------------------------
import numpy as np                     # For numerical operations and array handling
import joblib                          # For saving/loading Python objects like models and scalers
from sklearn import datasets           # To load sample datasets like Iris
from sklearn.model_selection import train_test_split  # For splitting data into train and test sets
from sklearn.preprocessing import StandardScaler      # For standardizing feature values
from sklearn.linear_model import LogisticRegression   # For logistic regression model


# -----------------------------
# Load and inspect the Iris dataset
# -----------------------------
iris = datasets.load_iris()  # Load the Iris dataset (a well-known classification dataset)
print(iris)  # Show the entire dataset structure (for inspection)


# -----------------------------
# Prepare feature and label data
# -----------------------------
X = iris.data[:, :2]  # Use only the first two features: sepal length and width
y = iris.target       # Target labels (0, 1, 2) representing the three iris species

# Print X-independent vars and Y-dependent var
print("Sepal Length\tSepal Width\tClass")
for i in range(len(X)):
    print(f"{X[i][0]:.2f}\t\t{X[i][1]:.2f}\t\t{y[i]}")


# -----------------------------
# Split dataset into training and testing sets
# -----------------------------
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)


# -----------------------------
# Standardize input features
# -----------------------------
# Standardize the features to ensure fair and efficient learning during model training.
# Standardize the input features to have zero mean and unit variance — a critical preprocessing
# step to ensure fair and efficient learning during model training.
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)  # Fit on training data and transform it


# -----------------------------
# Train a logistic regression model
# -----------------------------
log_reg = LogisticRegression(multi_class='multinomial', solver='lbfgs', max_iter=200)
# multi_class='multinomial': This tells the model to perform multiclass classification using a softmax function.
# solver='lbfgs': Specifies the optimization algorithm.
# max_iter=200: Sets the maximum number of iterations the solver should run to find the best model parameters.

log_reg.fit(X_train_scaled, y_train)  # Train the model using the scaled training data


# -----------------------------
# Save trained model and scaler
# -----------------------------
joblib.dump(log_reg, 'logistic_model.pkl')  # Save the trained logistic regression model
joblib.dump(scaler, 'scaler.pkl')           # Save the fitted scaler


# -----------------------------
# Load model and make a prediction
# -----------------------------
# --- Later or in a separate script: load and use the model for prediction ---

model = joblib.load('logistic_model.pkl')   # Load the trained model
scaler = joblib.load('scaler.pkl')          # Load the fitted scaler


# -----------------------------
# Accept user input and make prediction
# -----------------------------
# Get input from the user for sepal dimensions
sepal_length = float(input("Enter Sepal Length (cm): "))  # Input sepal length
sepal_width = float(input("Enter Sepal Width (cm): "))    # Input sepal width

# Prepare the input data as a 2D array and scale it using the same scaler used during training
user_input = np.array([[sepal_length, sepal_width]])       # Create 2D array for prediction
user_input_scaled = scaler.transform(user_input)           # Apply the saved scaler

# Predict the class label using the trained model
prediction = model.predict(user_input_scaled)

# Convert numerical prediction back to class name and display the result
class_names = iris.target_names                            # ['setosa', 'versicolor', 'virginica']
print(f"Predicted Class: {class_names[prediction[0]]}")    # Display the predicted class
