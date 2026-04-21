# -----------------------------
# Import necessary libraries
# -----------------------------
import numpy as np
import matplotlib.pyplot as plt
import joblib                              # For saving model and scaler
from sklearn import datasets
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score, classification_report


# -----------------------------
# Load and prepare the dataset
# -----------------------------
iris = datasets.load_iris()                # Load Iris dataset
print(iris)                                # Print dataset description
X = iris.data[:, :2]                       # Use first two features for 2D visualization
y = iris.target                            # Labels (0 = Setosa, 1 = Versicolor, 2 = Virginica)


# -----------------------------
# Split and standardize the data
# -----------------------------
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

scaler = StandardScaler()
X_train = scaler.fit_transform(X_train)
X_test = scaler.transform(X_test)


# -----------------------------
# Train SVM model
# -----------------------------
svm_model = SVC(kernel='rbf', C=1.0, gamma='scale')  # RBF kernel
svm_model.fit(X_train, y_train)                      # Train the model


# -----------------------------
# Evaluate the model
# -----------------------------
y_pred = svm_model.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)

print(f"Model Accuracy: {accuracy:.2f}")
print("\nClassification Report:\n", classification_report(y_test, y_pred))


# -----------------------------
# Save the model and scaler
# -----------------------------
joblib.dump(svm_model, 'svm_model.pkl')    # Save trained SVM model
joblib.dump(scaler, 'scaler.pkl')          # Save fitted scaler


# -----------------------------
# Function to plot decision boundary
# -----------------------------
def plot_decision_boundary(model, X, y):
    """
    Function to plot decision boundary of SVM.
    """
    h = 0.02  # Step size for mesh grid
    x_min, x_max = X[:, 0].min() - 1, X[:, 0].max() + 1
    y_min, y_max = X[:, 1].min() - 1, X[:, 1].max() + 1

    xx, yy = np.meshgrid(np.arange(x_min, x_max, h),
                         np.arange(y_min, y_max, h))

    # Predict on mesh grid
    Z = model.predict(scaler.transform(np.c_[xx.ravel(), yy.ravel()]))
    Z = Z.reshape(xx.shape)

    # Plot contour and data points
    plt.contourf(xx, yy, Z, alpha=0.3, cmap=plt.cm.coolwarm)
    plt.scatter(X[:, 0], X[:, 1], c=y, edgecolors='k', cmap=plt.cm.coolwarm)

    plt.xlabel("Sepal Length")
    plt.ylabel("Sepal Width")
    plt.title("SVM Decision Boundary on Iris Dataset")
    plt.show()


# -----------------------------
# Visualize decision boundary
# -----------------------------
plot_decision_boundary(svm_model, X, y)
