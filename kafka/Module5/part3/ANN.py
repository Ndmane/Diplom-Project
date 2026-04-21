# -----------------------------
# Import necessary libraries
# -----------------------------
import numpy as np
import matplotlib.pyplot as plt
import tensorflow as tf
from tensorflow import keras
import joblib                                # For saving model and scaler
from sklearn import datasets
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, classification_report


# -----------------------------
# Load and prepare the dataset
# -----------------------------
iris = datasets.load_iris()  # Load Iris dataset
X = iris.data[:, :2]         # Use first two features for 2D visualization
y = iris.target              # Labels (0 = Setosa, 1 = Versicolor, 2 = Virginica)


# -----------------------------
# Split and standardize the data
# -----------------------------
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

scaler = StandardScaler()
X_train = scaler.fit_transform(X_train)
X_test = scaler.transform(X_test)


# -----------------------------
# Convert labels to one-hot encoding
# -----------------------------
y_train_onehot = keras.utils.to_categorical(y_train, num_classes=3)
y_test_onehot = keras.utils.to_categorical(y_test, num_classes=3)


# -----------------------------
# Build and compile the ANN model
# -----------------------------
model = keras.Sequential([
    keras.layers.Dense(10, activation='relu', input_shape=(2,)),  # Hidden Layer 1 (10 neurons, ReLU)
    keras.layers.Dense(10, activation='relu'),  # Hidden Layer 2 (10 neurons, ReLU)
    keras.layers.Dense(3, activation='softmax')  # Output Layer (3 neurons for 3 classes, Softmax for probabilities)
])

model.compile(optimizer='adam',
              loss='categorical_crossentropy',
              metrics=['accuracy'])


# -----------------------------
# Train the model
# -----------------------------
history = model.fit(X_train, y_train_onehot, epochs=100, verbose=0, batch_size=5)  # Train with 100 epochs


# -----------------------------
# Predict and evaluate the model
# -----------------------------
y_pred_prob = model.predict(X_test)  # Get probabilities
y_pred = np.argmax(y_pred_prob, axis=1)  # Convert probabilities to class labels

accuracy = accuracy_score(y_test, y_pred)
print(f"Model Accuracy: {accuracy:.2f}")
print("\nClassification Report:\n", classification_report(y_test, y_pred))


# -----------------------------
# Save the model and scaler
# -----------------------------
model.save('ann_model.keras')  # Save trained ANN model in Keras format
joblib.dump(scaler, 'scaler.pkl')        # Save fitted scaler


# -----------------------------
# Function to plot decision boundary
# -----------------------------
def plot_decision_boundary_ann(model, X, y):
    """
    Function to visualize ANN decision boundary
    """
    h = 0.02  # Step size for mesh grid
    x_min, x_max = X[:, 0].min() - 1, X[:, 0].max() + 1
    y_min, y_max = X[:, 1].min() - 1, X[:, 1].max() + 1
    xx, yy = np.meshgrid(np.arange(x_min, x_max, h),
                         np.arange(y_min, y_max, h))

    # Predict for each mesh point
    Z = model.predict(scaler.transform(np.c_[xx.ravel(), yy.ravel()]))
    Z = np.argmax(Z, axis=1)  # Convert probabilities to class labels
    Z = Z.reshape(xx.shape)

    # Plot decision boundary
    plt.contourf(xx, yy, Z, alpha=0.3, cmap=plt.cm.coolwarm)

    # Scatter plot of actual data points
    plt.scatter(X[:, 0], X[:, 1], c=y, edgecolors='k', cmap=plt.cm.coolwarm)

    plt.xlabel("Sepal Length")
    plt.ylabel("Sepal Width")
    plt.title("ANN Decision Boundary on Iris Dataset")
    plt.show()


# -----------------------------
# Visualize the decision boundary
# -----------------------------
plot_decision_boundary_ann(model, X, y)
