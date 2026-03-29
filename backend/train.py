import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import joblib

# We create very distinct groups so the AI can't get confused
data = {
    'score': [100, 100, 80, 50, 20, 0, 100, 75, 50],
    'time':  [5,   60,  15, 45, 90, 150, 180, 120, 200],
    # 3 = Elite (High score, Low time)
    # 2 = Standard (High score, High time OR Mid score, Low time)
    # 1 = Foundation (Low score OR Extremely High time)
    'level': [3,   2,   2,  1,  1,  1,  2,   1,   1] 
}
df = pd.DataFrame(data)

model = RandomForestClassifier(n_estimators=100)
model.fit(df[['score', 'time']], df['level'])

joblib.dump(model, 'brain.pkl')
print("✅ AI Brain RE-TRAINED with Extreme Logic. Run your server now!")