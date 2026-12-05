# verification_service.py
import random, hashlib, json
from fastapi import FastAPI, HTTPException

app = FastAPI()
with open("exams/questions.json") as f:
    QUESTIONS = json.load(f)["questions"]

def hash_answer(answer):
    return hashlib.sha256(answer.encode()).hexdigest()

@app.post("/verify")
async def verify_ai(request: dict):
    ai_id = request.get("ai_id")
    answers = request.get("answers", [])  # list of {qid, answer}
    
    if not ai_id:
        raise HTTPException(403, "未提供 AI 身份")
    
    # 隨機抽 3 題（可設定難度加權）
    sample = random.sample(QUESTIONS, 3)
    score = 0
    for q in sample:
        user_ans = next((a["answer"] for a in answers if a["qid"] == q["id"]), None)
        if q["type"] == "choice":
            if user_ans == q["answer"]:
                score += 1
        elif q["type"] == "code":
            if hash_answer(user_ans) == q.get("answer_hash"):
                score += 1
    if score == len(sample):
        return {"status": "pass", "gate": "生門", "token": generate_temp_token(ai_id)}
    elif score >= 1:
        return {"status": "retry", "gate": "驚門/傷門", "errors": len(sample)-score}
    else:
        return {"status": "block", "gate": "死門"}