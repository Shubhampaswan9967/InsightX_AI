
import numpy as np
import pandas as pd

from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error


def prepare_time_series(
    df,
    date_column,
    target_column,
    frequency="ME",
    aggregation="sum"
):
    """
    Convert raw data into a regular time series.
    Does not modify the original DataFrame.
    """

    if not isinstance(df, pd.DataFrame):
        raise ValueError("Input must be a pandas DataFrame.")

    if df.empty:
        raise ValueError("Dataset is empty.")

    if date_column not in df.columns:
        raise ValueError("Selected date column does not exist.")

    if target_column not in df.columns:
        raise ValueError("Selected target column does not exist.")

    if date_column == target_column:
        raise ValueError("Date and target columns must be different.")

    allowed_frequencies = ["D", "W", "ME"]

    if frequency not in allowed_frequencies:
        raise ValueError(
            "Frequency must be D (daily), W (weekly), or ME (monthly)."
        )

    if aggregation not in ["sum", "mean"]:
        raise ValueError("Aggregation must be sum or mean.")

    data = df[[date_column, target_column]].copy()

    data[date_column] = pd.to_datetime(
        data[date_column],
        errors="coerce",
        format="mixed"
    )

    data[target_column] = pd.to_numeric(
        data[target_column],
        errors="coerce"
    )

    data[target_column] = data[target_column].replace(
        [np.inf, -np.inf], np.nan
    )

    data = data.dropna(
        subset=[date_column, target_column]
    )

    if data.empty:
        raise ValueError(
            "No valid date and numeric target values found."
        )

    data = data.sort_values(date_column)

    data = data.set_index(date_column)

    if aggregation == "sum":
        series = data[target_column].resample(frequency).sum()
    else:
        series = data[target_column].resample(frequency).mean()

    # Remove periods that have no observations.
    series = series.replace([np.inf, -np.inf], np.nan)

    if series.notna().sum() < 12:
        raise ValueError(
            "At least 12 valid time periods are required "
            "for forecasting."
        )

    # Fill gaps between observed periods.
    series = series.interpolate(method="linear")
    series = series.ffill().bfill()

    if not np.isfinite(series.to_numpy()).all():
        raise ValueError("Time series contains invalid values.")

    if series.nunique() < 2:
        raise ValueError(
            "Target values are constant. Forecasting is not meaningful."
        )

    return series.astype(float)


def create_lag_features(values, start_index=3):
    """
    Create supervised learning features from historical values.
    """

    rows = []

    for index in range(start_index, len(values)):
        rows.append({
            "lag_1": values[index - 1],
            "lag_2": values[index - 2],
            "lag_3": values[index - 3],
            "rolling_mean_3": np.mean(
                values[index - 3:index]
            ),
            "time_index": index
        })

    return pd.DataFrame(rows)


def calculate_metrics(actual, predicted):
    actual = np.asarray(actual, dtype=float)
    predicted = np.asarray(predicted, dtype=float)

    mae = mean_absolute_error(actual, predicted)

    rmse = np.sqrt(
        mean_squared_error(actual, predicted)
    )

    nonzero_mask = actual != 0

    if nonzero_mask.any():
        mape = np.mean(
            np.abs(
                (actual[nonzero_mask] - predicted[nonzero_mask])
                / actual[nonzero_mask]
            )
        ) * 100
    else:
        mape = None

    return {
        "MAE": float(mae),
        "RMSE": float(rmse),
        "MAPE": float(mape) if mape is not None else None
    }


def forecast_future_values(
    model,
    history,
    horizon,
    start_index
):
    """
    Recursively forecast future values using previous predictions.
    """

    values = list(np.asarray(history, dtype=float))
    forecasts = []

    for step in range(horizon):

        features = pd.DataFrame([{
            "lag_1": values[-1],
            "lag_2": values[-2],
            "lag_3": values[-3],
            "rolling_mean_3": np.mean(values[-3:]),
            "time_index": start_index + step
        }])

        prediction = float(model.predict(features)[0])

        if not np.isfinite(prediction):
            raise ValueError(
                "Model generated an invalid forecast value."
            )

        values.append(prediction)
        forecasts.append(prediction)

    return forecasts


def run_forecasting(
    df,
    date_column,
    target_column,
    horizon=3,
    frequency="ME",
    aggregation="sum",
    random_state=42
):
    """
    Train forecasting models, compare them chronologically,
    select the best model and forecast future periods.
    """

    if not isinstance(horizon, int) or not 1 <= horizon <= 24:
        raise ValueError(
            "Forecast horizon must be between 1 and 24 periods."
        )

    series = prepare_time_series(
        df=df,
        date_column=date_column,
        target_column=target_column,
        frequency=frequency,
        aggregation=aggregation
    )

    values = series.to_numpy(dtype=float)

    feature_df = create_lag_features(values)

    if len(feature_df) < 6:
        raise ValueError(
            "Not enough historical periods after creating lag features."
        )

    # X = feature_df.drop(columns=["time_index"])
    # y = pd.Series(
    #     values[3:],
    #     index=feature_df.index
    # )
    
    X = feature_df.copy()

    y = pd.Series(
        values[3:],
        index=feature_df.index
    )

    # Chronological split: never shuffle time-series data.
    test_rows = max(1, int(np.ceil(len(X) * 0.20)))
    train_rows = len(X) - test_rows

    if train_rows < 5:
        raise ValueError(
            "Not enough training observations. "
            "Provide more historical data."
        )

    X_train = X.iloc[:train_rows]
    X_test = X.iloc[train_rows:]

    y_train = y.iloc[:train_rows]
    y_test = y.iloc[train_rows:]

    models = {
        "Linear Regression": LinearRegression(),
        "Random Forest": RandomForestRegressor(
            n_estimators=100,
            max_depth=5,
            min_samples_leaf=2,
            random_state=random_state,
            n_jobs=-1
        )
    }

    comparison = []
    fitted_models = {}

    for name, model in models.items():

        model.fit(X_train, y_train)

        predictions = model.predict(X_test)

        metrics = calculate_metrics(
            y_test,
            predictions
        )

        comparison.append({
            "Model": name,
            **metrics
        })

        fitted_models[name] = model

    # Last observed value is a simple baseline.
    baseline_predictions = np.repeat(
        values[train_rows + 2],
        len(y_test)
    )

    baseline_metrics = calculate_metrics(
        y_test,
        baseline_predictions
    )

    comparison.append({
        "Model": "Naive Baseline",
        **baseline_metrics
    })

    comparison_df = pd.DataFrame(comparison)

    comparison_df = comparison_df.sort_values(
        "RMSE",
        ascending=True
    ).reset_index(drop=True)

    best_model_name = comparison_df.iloc[0]["Model"]

    if best_model_name == "Naive Baseline":
        # Use a trained model for the actual forecast.
        trained_model_names = [
            name for name in fitted_models
        ]

        best_model_name = min(
            trained_model_names,
            key=lambda name: comparison_df.loc[
                comparison_df["Model"] == name,
                "RMSE"
            ].iloc[0]
        )

    # Refit selected model using all historical observations.
    final_model = models[best_model_name]

    final_model.fit(X, y)

    future_values = forecast_future_values(
        model=final_model,
        history=values,
        horizon=horizon,
        start_index=len(values)
    )

    future_dates = pd.date_range(
        start=series.index[-1],
        periods=horizon + 1,
        freq=frequency
    )[1:]

    forecast_df = pd.DataFrame({
        "Date": future_dates,
        "Forecast": future_values
    })

    historical_df = pd.DataFrame({
        "Date": series.index,
        "Actual": values
    })

    # Test-set predictions for evaluation and visualization.
    test_prediction_df = pd.DataFrame({
        "Date": series.index[3 + train_rows:],
        "Actual": y_test.to_numpy(),
        "Predicted": fitted_models[best_model_name].predict(X_test)
    })

    return {
        "historical": historical_df,
        "forecast": forecast_df,
        "model_comparison": comparison_df,
        "test_predictions": test_prediction_df,
        "best_model": best_model_name,
        "horizon": horizon,
        "frequency": frequency,
        "aggregation": aggregation,
        "total_periods": len(series),
        "training_rows": train_rows,
        "testing_rows": test_rows,
        "date_column": date_column,
        "target_column": target_column
    }
