const express = require('express');
const axios = require('axios');
const cors = require('cors');
const { createClient } = require('@supabase/supabase-js');

const app = express();

// Middleware
app.use(cors());
app.use(express.json());

// 1. ตั้งค่า Supabase 
// (ตรวจสอบ URL และ Key ของคุณให้ถูกต้องอีกครั้งในหน้า Project Settings)
const SUPABASE_URL = 'https://mioovuzjigkondasodbb.supabase.co';
const SUPABASE_KEY = 'sb_publishable_FlaXE1sJrmFrIsixv_LPPg_TFrOGuaH';
const supabase = createClient(SUPABASE_URL, SUPABASE_KEY);

// 2. Endpoint สำหรับรับคำตอบจากหน้าเว็บ quiz.html
app.post('/api/quiz', async (req, res) => {
    try {
        // รับข้อมูลจาก Frontend
        const { answers, user_name, user_id } = req.body;

        console.log(`🔍 Processing quiz for: ${user_name} (ID: ${user_id})`);

        // --- ขั้นตอนที่ A: ส่งไปหา Python AI (Flask) ---
        // เราจะส่ง answers ไปให้ Python วิเคราะห์
        const aiResponse = await axios.post('http://localhost:5000/predict', {
            answers: answers
        });

        // ดึงข้อมูลจากก้อนที่ Python ส่งมา (อ้างอิงตามโครงสร้าง app.py ของคุณ)
        // Python ส่ง: { "success": true, "prediction": [...], "top_career": "...", "detail_scores": {...} }
        const fullScores = aiResponse.data.detail_scores;
        const topCareerName = aiResponse.data.top_career;

        // --- ขั้นตอนที่ B: บันทึกลง Supabase (ทำเฉพาะเมื่อมีการ Login / มี user_id) ---
        if (user_id && user_id !== 'null' && user_id !== undefined) {
            const { data, error } = await supabase
                .from('quiz_results')
                .insert([
                    {
                        user_id: user_id,
                        user_name: user_name,
                        answers: answers,           // เก็บเป็น Array [0, 1, 2...]
                        full_result: fullScores,    // เก็บเป็น JSON { "Back-end": 99, ... }
                        top_career: topCareerName   // เก็บเป็นชื่ออาชีพจริงๆ
                    }
                ]);

            if (error) {
                console.error("❌ Supabase Insert Error:", error.message);
                // เราไม่ส่ง error กลับไปหา user เพื่อให้หน้าเว็บยังทำงานต่อไปได้แม้บันทึกล้มเหลว
            } else {
                console.log("✅ Data saved to Supabase successfully");
            }
        } else {
            console.log("⚠️ Guest user: Result will not be saved to database.");
        }

        // --- ขั้นตอนที่ C: ส่งผลลัพธ์กลับไปให้หน้า quiz.html แสดงผล ---
        res.json({
            success: true,
            prediction: fullScores,    // ส่งก้อน Object คะแนนไปวาดกราฟ
            top_career: topCareerName, // ส่งชื่ออาชีพไปโชว์ในช่องแนะนำ
            message: user_id ? "วิเคราะห์และบันทึกข้อมูลเรียบร้อย" : "วิเคราะห์เรียบร้อย (ไม่ได้บันทึกเพราะไม่ได้ Login)"
        });

    } catch (error) {
        console.error("❌ Server Error:", error.message);
        res.status(500).json({
            success: false,
            error: "ไม่สามารถเชื่อมต่อกับ AI Server ได้ กรุณาตรวจสอบว่า python app.py ทำงานอยู่"
        });
    }
});

// กำหนด Port และเริ่มรัน Server
const PORT = 3000;
app.listen(PORT, () => {
    console.log(`=========================================`);
    console.log(`🚀 Node.js Server is running on Port ${PORT}`);
    console.log(`🔗 API Endpoint: http://localhost:${PORT}/api/quiz`);
    console.log(`=========================================`);
});