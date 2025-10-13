"""
Demonstration script for TimeSeriesForecaster wrapper.
Shows basic usage and functionality.
"""

import pandas as pd
import numpy as np
from time_series_forecaster import TimeSeriesForecaster

# Create synthetic time series data
print("Creating synthetic time series data...")
np.random.seed(42)
dates = pd.date_range('2020-01-01', periods=365, freq='D')
trend = np.linspace(100, 150, 365)
weekly = 10 * np.sin(2 * np.pi * np.arange(365) / 7)
noise = np.random.randn(365) * 5

data = pd.DataFrame({
    'ds': dates,
    'y': trend + weekly + noise
})

print(f"Data shape: {data.shape}")
print(f"Date range: {data['ds'].min()} to {data['ds'].max()}")
print()

# Initialize and train the forecaster
print("Training forecaster...")
forecaster = TimeSeriesForecaster()
metrics = forecaster.train(data, yearly_seasonality=False, weekly_seasonality=True)

print("Training metrics:")
for key, value in metrics.items():
    print(f"  {key}: {value}")
print()

# Make predictions
print("Making predictions for next 30 days...")
future = forecaster.predict(periods=30, freq='D')

print(f"Predictions shape: {future.shape}")
print("\nFirst 5 predictions:")
print(future.head())
print()
print(f"Prediction range: {future['yhat'].min():.2f} to {future['yhat'].max():.2f}")
print()

# Save the model
print("Saving model...")
forecaster.save('demo_model.pkl')
print("Model saved to: demo_model.pkl")
print()

# Load the model
print("Loading model...")
loaded = TimeSeriesForecaster.load('demo_model.pkl')
print("Model loaded successfully!")
print(f"Is trained: {loaded.is_trained()}")
print()

# Make predictions with loaded model
print("Making predictions with loaded model...")
future_loaded = loaded.predict(periods=10, freq='D')
print(f"Predictions shape: {future_loaded.shape}")
print("\nFirst 5 predictions:")
print(future_loaded.head())

print("\nDemo completed successfully!")
