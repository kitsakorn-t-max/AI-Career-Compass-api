from flask import Flask, request, jsonify
from flask_cors import CORS
import joblib
import os
import numpy as np

app = Flask(__name__)
CORS(app)

# ระบุชื่อไฟล์โมเดลให้ตรงกับในโฟลเดอร์ของคุณ
model_path = 'career_model.pkl'

if os.path.exists(model_path):
    model = joblib.load(model_path)
    print(f"✅ Successfully loaded: {model_path}")
else:
    print(f"❌ Error: {model_path} not found!")

@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.json
        # ตรวจสอบว่ามีข้อมูล answers ส่งมาหรือไม่
        if 'answers' not in data:
            return jsonify({"error": "No answers provided"}), 400
        
        # เตรียมข้อมูลให้อยู่ในรูปแบบ 2D Array สำหรับ Model
        # user_answers ควรจะเป็น [0, 1, 2, 3, 4, 5, 6]
        features = np.array(data['answers']).reshape(1, -1)
        
        # ทำนายความน่าจะเป็นของแต่ละอาชีพ
        probs = model.predict_proba(features)[0]
        classes = model.classes_

        # สร้าง Dictionary สรุปคะแนนทุกอาชีพ (เป็น %)
        all_scores = {career: round(float(p) * 100, 2) for career, p in zip(classes, probs)}
        
        # หาอาชีพที่ได้คะแนนสูงสุด
        top_career = classes[np.argmax(probs)]

        # ส่งกลับในรูปแบบที่ Frontend (JS) คาดหวัง
        return jsonify({
            "success": True,
            "prediction": list(all_scores.values()), 
            "top_career": str(top_career),
            "detail_scores": all_scores
        })

    except Exception as e:
        print(f"Predict Error: {str(e)}")
        return jsonify({"success": False, "error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)