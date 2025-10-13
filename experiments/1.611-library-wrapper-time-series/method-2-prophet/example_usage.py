"""
Example usage of the Prophet Time Series Forecaster wrapper.

This script demonstrates the key features and typical workflow.
"""

import pandas as pd
import numpy as np
from time_series_forecaster import TimeSeriesForecaster


def main():
    print("="*70)
    print("  Prophet Time Series Forecaster - Example Usage")
    print("="*70)

    # Create synthetic time series data
    print("\n1. Creating synthetic time series data...")
    np.random.seed(42)
    dates = pd.date_range('2020-01-01', periods=365, freq='D')
    trend = np.linspace(100, 150, 365)
    weekly = 10 * np.sin(2 * np.pi * np.arange(365) / 7)
    noise = np.random.randn(365) * 5

    data = pd.DataFrame({
        'ds': dates,
        'y': trend + weekly + noise
    })
    print(f"   Created {len(data)} data points")
    print(f"   Date range: {data['ds'].min().date()} to {data['ds'].max().date()}")
    print(f"   Value range: {data['y'].min():.2f} to {data['y'].max():.2f}")

    # Initialize and train
    print("\n2. Training the forecaster...")
    forecaster = TimeSeriesForecaster()
    metrics = forecaster.train(data, yearly_seasonality=False)

    print("   Training metrics:")
    for key, value in metrics.items():
        print(f"     {key}: {value}")

    # Generate predictions
    print("\n3. Generating 30-day forecast...")
    future = forecaster.predict(periods=30, freq='D')
    print(f"   Generated {len(future)} predictions")
    print(f"   Forecast range: {future['ds'].min().date()} to {future['ds'].max().date()}")

    print("\n   First 5 predictions:")
    print(future.head().to_string(index=False))

    # Calculate average prediction interval width
    interval_width = (future['yhat_upper'] - future['yhat_lower']).mean()
    print(f"\n   Average prediction interval width: {interval_width:.2f}")

    # Save model
    print("\n4. Saving model...")
    filepath = 'example_model.pkl'
    forecaster.save(filepath)
    print(f"   Model saved to {filepath}")

    # Load model
    print("\n5. Loading model...")
    loaded = TimeSeriesForecaster.load(filepath)
    print(f"   Model loaded successfully")
    print(f"   Training metadata preserved: {loaded._training_metadata['n_samples']} samples")

    # Make prediction with loaded model
    print("\n6. Making prediction with loaded model...")
    future2 = loaded.predict(periods=7, freq='D')
    print(f"   Generated {len(future2)} predictions for next week")
    print("\n   Next week forecast:")
    print(future2.to_string(index=False))

    # Cleanup
    import os
    os.remove(filepath)
    print(f"\n7. Cleaned up {filepath}")

    print("\n" + "="*70)
    print("  Example complete!")
    print("="*70)


if __name__ == '__main__':
    main()
