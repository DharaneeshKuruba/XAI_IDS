import pandas as pd
import numpy as np
import os

# Create data directory
os.makedirs('data', exist_ok=True)

# Create minimal CIC-IDS2017 dataset with required structure
np.random.seed(42)
n_samples = 1000

# Generate synthetic network flow data
data = {
    'Flow ID': [f'flow_{i}' for i in range(n_samples)],
    'Source IP': [f'192.168.{i%256}.{i%256}' for i in range(n_samples)],
    'Destination IP': [f'10.0.{i%256}.{i%256}' for i in range(n_samples)],
    'Timestamp': pd.date_range('2017-01-01', periods=n_samples, freq='S'),
}

# Add numeric features (simulating network flow statistics)
numeric_features = {}
for i in range(20):
    numeric_features[f'Feature_{i}'] = np.random.rand(n_samples) * 100

data.update(numeric_features)

# Add categorical feature
data['Protocol'] = np.random.choice(['TCP', 'UDP', 'ICMP'], n_samples)

# Add label (80% benign, 20% malicious)
data['Label'] = np.random.choice(['BENIGN', 'BENIGN', 'BENIGN', 'BENIGN', 'DDoS'], n_samples)

df = pd.DataFrame(data)
df.to_csv('data/CIC-IDS2017.csv', index=False)
print(f"Created synthetic dataset: {df.shape[0]} rows, {df.shape[1]} columns")
print(df.head())
