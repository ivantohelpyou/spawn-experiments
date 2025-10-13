"""
Example usage of TimeSeriesForecaster (Prophet wrapper).

Demonstrates all core functionality with realistic time series data.
"""

import pandas as pd
import numpy as np
from time_series_forecaster import TimeSeriesForecaster


def main():
    print("=" * 70)
    print("TimeSeriesForecaster Example - Prophet Wrapper")
    print("=" * 70)

    # Create synthetic time series data
    print("\n1. Creating synthetic time series data...")
    np.random.seed(42)
    dates = pd.date_range('2020-01-01', periods=365, freq='D')
    trend = np.linspace(100, 150, 365)
    weekly_seasonality = 10 * np.sin(2 * np.pi * np.arange(365) / 7)
    noise = np.random.randn(365) * 5

    data = pd.DataFrame({
        'ds': dates,
        'y': trend + weekly_seasonality + noise
    })

    print(f"   Created {len(data)} daily observations")
    print(f"   Date range: {data['ds'].min()} to {data['ds'].max()}")
    print(f"   Value range: {data['y'].min():.2f} to {data['y'].max():.2f}")

    # Train forecaster
    print("\n2. Training forecaster...")
    forecaster = TimeSeriesForecaster()
    metrics = forecaster.train(data)

    print("   Training metrics:")
    for key, value in metrics.items():
        print(f"     {key}: {value}")

    # Make predictions
    print("\n3. Generating 30-day forecast...")
    forecast = forecaster.predict(periods=30, freq='D')

    print(f"   Generated {len(forecast)} predictions")
    print(f"   Forecast dates: {forecast['ds'].min()} to {forecast['ds'].max()}")
    print("\n   Sample predictions:")
    print(forecast.head(5).to_string(index=False))

    # Make weekly predictions
    print("\n4. Generating 4-week forecast...")
    weekly_forecast = forecaster.predict(periods=4, freq='W')

    print(f"   Generated {len(weekly_forecast)} weekly predictions")
    print("\n   Weekly predictions:")
    print(weekly_forecast.to_string(index=False))

    # Save and load model
    print("\n5. Testing save/load functionality...")
    model_path = 'prophet_model.pkl'
    forecaster.save(model_path)
    print(f"   Model saved to: {model_path}")

    loaded_forecaster = TimeSeriesForecaster.load(model_path)
    print(f"   Model loaded successfully")

    # Verify loaded model works
    loaded_forecast = loaded_forecaster.predict(periods=5, freq='D')
    print(f"\n   Loaded model prediction (5 days):")
    print(loaded_forecast.to_string(index=False))

    print("\n" + "=" * 70)
    print("Example completed successfully!")
    print("=" * 70)


if __name__ == "__main__":
    main()
