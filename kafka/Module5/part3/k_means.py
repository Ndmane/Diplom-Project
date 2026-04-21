# -----------------------------
# Import necessary libraries
# -----------------------------
import numpy as np
import matplotlib.pyplot as plt
import joblib                              # For saving model and scaler
from sklearn import datasets
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans


# -----------------------------
# Load and prepare the Iris dataset
# -----------------------------
iris = datasets.load_iris()                # Load the dataset containing flower measurements
X = iris.data[:, :2]                       # Use only the first two features for easy 2D visualization
y = iris.target                            # True labels (used only for visualization, not for training)


# -----------------------------
# Standardize the features
# -----------------------------
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)         # Transform the data to have zero mean and unit variance


# -----------------------------
# Apply K-Means clustering
# -----------------------------
kmeans = KMeans(n_clusters=3, random_state=42, n_init=10)
y_kmeans = kmeans.fit_predict(X_scaled)    # Fit K-Means and assign each data point to a cluster


# -----------------------------
# Save the fitted model and scaler
# -----------------------------
joblib.dump(kmeans, 'kmeans_model.pkl')    # Save trained K-Means model
joblib.dump(scaler, 'scaler.pkl')          # Save fitted scaler


# -----------------------------
# Function to plot decision boundaries
# -----------------------------
def plot_decision_boundary_kmeans(model, X):
    """
    Function to visualize the decision boundaries of K-Means clustering.
    It generates a grid of points, predicts their cluster assignments, and plots them as a background color.
    """
    h = 0.02  # Step size of the grid for plotting decision regions
    x_min, x_max = X[:, 0].min() - 1, X[:, 0].max() + 1  # Define x-axis range
    y_min, y_max = X[:, 1].min() - 1, X[:, 1].max() + 1  # Define y-axis range

    # Create a mesh grid (a grid of points covering the entire feature space)
    xx, yy = np.meshgrid(np.arange(x_min, x_max, h),
                         np.arange(y_min, y_max, h))

    # Predict the cluster for each point in the grid
    Z = model.predict(np.c_[xx.ravel(), yy.ravel()])
    Z = Z.reshape(xx.shape)  # Reshape to match the grid shape for visualization

    # Plot the decision boundary using filled contour plot
    plt.contourf(xx, yy, Z, alpha=0.3, cmap=plt.cm.coolwarm)

    # Scatter plot of actual data points, colored by their predicted cluster
    plt.scatter(X[:, 0], X[:, 1], c=y_kmeans, edgecolors='k', cmap=plt.cm.coolwarm, marker="o", label="Data Points")

    # Plot centroids of the clusters
    centroids = model.cluster_centers_
    plt.scatter(centroids[:, 0], centroids[:, 1], s=200, c='yellow', edgecolors='k', marker="X", label="Centroids")

    # Labels and title
    plt.xlabel("Sepal Length (Standardized)")
    plt.ylabel("Sepal Width (Standardized)")
    plt.title("K-Means Clustering on Iris Dataset")
    plt.legend()
    plt.show()


# -----------------------------
# Visualize the clustering result
# -----------------------------
plot_decision_boundary_kmeans(kmeans, X_scaled)
