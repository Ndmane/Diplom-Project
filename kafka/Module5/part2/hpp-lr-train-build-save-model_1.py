import numpy as np
from sklearn.linear_model import LinearRegression
import joblib  # For saving/loading the trained model

# ----------------------------------------------
# Training Data
# Input features: [area in square meters, number of bedrooms]
# Output: price in million KZT
# ----------------------------------------------
X = np.array([
    [90, 2],
    [140, 3],
    [186, 3],
    [232, 4],
    [279, 4]
])

y = np.array([30, 50, 60, 95, 110])  # Target house prices (in million KZT — Kazakhstan Tenge)

# ----------------------------------------------
# Model Training
# Train a Linear Regression model
# The model will learn the best-fit line:
#     price = a * area_in_m2 + b * bedrooms + c
# ----------------------------------------------
model = LinearRegression()
model.fit(X, y)  # Fit the model to the training data

# ----------------------------------------------
# Evaluation: Make a prediction for a new house
# Example: 100 sqft and 3 bedrooms
# ----------------------------------------------
new_house_area_m2 = 110  # 110 square meters - m²
new_house = np.array([[new_house_area_m2, 3]])
predicted_price = model.predict(new_house)
print(f"Predicted price for {new_house_area_m2} m² & 3 bedrooms: {predicted_price[0]:,.2f} million Tenge")

# ----------------------------------------------
# Inspect the learned parameters
# Coefficients represent how much the price changes
# with 1 unit increase in area (m²) or bedrooms
# ----------------------------------------------
print("Coefficient for area (m²) (a):", model.coef_[0])
print("Coefficient for bedrooms (b):", model.coef_[1])
print("Intercept (c):", model.intercept_)

# ----------------------------------------------
# Save the trained model for future use
# ----------------------------------------------
joblib.dump(model, 'linear_house_model.pkl')
print("Model saved as 'linear_house_model.pkl'")

# ----------------------------------------------
# Summary of what the model does during training:
# 1. Initializes with default coefficients (a, b, c)
# 2. Predicts prices on training data
# 3. Measures the prediction error
# 4. Adjusts coefficients to minimize the error
# 5. Repeats the process until the optimal fit is found
# ----------------------------------------------
