import pandas as pd
import numpy as np

# 1. นิยามอาชีพและสัดส่วนตลาด (อ้างอิงสถิติที่คุณหามา)
career_profiles = {
    "Back-end Developer": {"prob": 0.18, "pref": [0]}, 
    "Front-end Developer": {"prob": 0.16, "pref": [1]},
    "AI/ML Engineer": {"prob": 0.14, "pref": [2]},
    "Mobile / Full-stack Developer": {"prob": 0.17, "pref": [3]},
    "Data Scientist / Analyst": {"prob": 0.13, "pref": [4]},
    "Game Developer": {"prob": 0.10, "pref": [5]},
    "Cybersecurity Engineer": {"prob": 0.12, "pref": [6]}
}

def generate_row(career):
    pref_val = career_profiles[career]["pref"][0]
    row = []
    # แก้จาก 10 เป็น 7 ข้อตามแบบทดสอบจริง
    for i in range(7):
        # 80% ตอบตรงสาย, 20% ตอบมั่ว (Noise)
        if np.random.rand() < 0.8:
            ans = pref_val
        else:
            ans = np.random.choice([0, 1, 2, 3, 4, 5, 6])
        row.append(ans)
    return row

# 2. สร้างข้อมูล 200 แถว
data = []
careers = list(career_profiles.keys())
probs = [career_profiles[c]["prob"] for c in careers]

for _ in range(200):
    selected_career = np.random.choice(careers, p=probs)
    new_row = generate_row(selected_career)
    new_row.append(selected_career)
    data.append(new_row)

# 3. บันทึกเป็น CSV (แก้หัว Column เป็น 7 ข้อ)
cols = [f'q{i+1}' for i in range(7)] + ['target']
df = pd.DataFrame(data, columns=cols)
df.to_csv('mydata_expanded.csv', index=False)

print("✅ สร้างไฟล์ 'mydata_expanded.csv' สำเร็จ!")
print(df['target'].value_counts())