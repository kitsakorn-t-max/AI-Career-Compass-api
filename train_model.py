import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import joblib

# โหลดข้อมูล
df = pd.read_csv('mydata_expanded.csv')
X = df.drop('target', axis=1)
y = df['target']

# ใช้ Random Forest (เหมาะมากกับข้อมูลที่มีความหลากหลายสูง)
model = RandomForestClassifier(n_estimators=200, max_depth=10, random_state=42)
model.fit(X, y)

# เซฟโมเดลและรายชื่ออาชีพ
joblib.dump(model, 'career_model.pkl')
joblib.dump(model.classes_.tolist(), 'career_classes.pkl')

print("โมเดลพร้อมใช้งานแล้ว!")