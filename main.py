
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import IsolationForest
from sklearn.metrics import classification_report, confusion_matrix
from datetime import datetime, timedelta
import random

# Generate synthetic credit card transaction data
def generate_synthetic_data(n_samples=1000):
    data = []
    for _ in range(n_samples):
        transaction_amount = round(random.uniform(10, 200), 2)
        transaction_time = datetime.now() - timedelta(days=random.randint(0, 30))
        is_fraud = 0
        if random.random() < 0.02:  # 2% fraud rate
            is_fraud = 1
            transaction_amount = round(random.uniform(500, 1500), 2) # Fraudulent transactions tend to be larger
        data.append([transaction_time, transaction_amount, is_fraud])
    df = pd.DataFrame(data, columns=['transaction_time', 'transaction_amount', 'is_fraud'])
    return df

# Anomaly scoring function with adaptive threshold
def anomaly_scoring(model, data, threshold_multiplier=1.0):
    """
    Calculates anomaly scores and adapts the threshold based on the data.
    """
    scores = model.decision_function(data)
    threshold = np.quantile(scores, 0.05) * threshold_multiplier # Adjust threshold based on multiplier
    anomalies = data[scores < threshold]
    return scores, threshold, anomalies

# Main function
def main():
    # Generate synthetic data
    df = generate_synthetic_data()

    # Prepare data for the model
    X = df[['transaction_amount']]
    y = df['is_fraud']

    # Split data into training and testing sets
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42)

    # Train Isolation Forest model
    model = IsolationForest(n_estimators=100, contamination='auto', random_state=42)
    model.fit(X_train)

    # Initial anomaly scoring
    scores, threshold, anomalies = anomaly_scoring(model, X_test)

    # Evaluate performance
    y_pred = (scores < threshold).astype(int)
    print("Initial Classification Report:")
    print(classification_report(y_test, y_pred))
    print("Initial Confusion Matrix:")
    print(confusion_matrix(y_test, y_pred))

    # Adaptive Threshold Adjustment (Example: Increase threshold if too many false positives)
    # In a real system, this would be based on feedback or observed performance
    adjusted_multiplier = 1.2 # Example: Increase threshold by 20%
    scores_adjusted, threshold_adjusted, anomalies_adjusted = anomaly_scoring(model, X_test, threshold_multiplier=adjusted_multiplier)

    # Evaluate performance with adjusted threshold
    y_pred_adjusted = (scores_adjusted < threshold_adjusted).astype(int)
    print("\nAdjusted Classification Report:")
    print(classification_report(y_test, y_pred_adjusted))
    print("Adjusted Confusion Matrix:")
    print(confusion_matrix(y_test, y_pred_adjusted))

if __name__ == "__main__":
    main()