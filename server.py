# 제목: FastAPI 서버
#
# ▶ 가상환경 설정
# python -m venv venv
# Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
# .\venv\Scripts\Activate.ps1
# python.exe -m pip install --upgrade pip   # pip 업데이트
#
# ▶ 필수 패키지 설치
# pip install fastapi uvicorn python-dotenv
# pip install requests
# 
# ▶ 설치 확인
# pip list
#
# ▶ 실행
# uvicorn server:app --host 0.0.0.0 --port 8000 --reload   
#
# ▶ JSON Format 확인, 변경
# JSON Format: https://jsonformatter.curiousconcept.com/
#
# ▶ 확장 설치
# Thunder Client 

from fastapi import FastAPI, Body
from pydantic import BaseModel
from typing import Dict, Any                    # Dict, Any 직접 사용
from typing import List


# FastAPI 앱 초기화
# docs_url=None, redoc_url=None → 기본 Swagger, Redoc 문서 페이지 비활성화
app = FastAPI(docs_url=None, redoc_url=None)

@app.post("/text/")
async def chat(text: str = Body(..., media_type="text/plain")):
    print("받은 텍스트:", text)
    return {"text": text}

@app.post("/message/")
async def message(text: str = Body(..., media_type="text/plain")):
    print("받은 텍스트:", text)
    return {"text": text}

@app.post("/json/")
async def chat(payload: Dict[str, Any] = Body(...)):
    # 예: 특정 필드 접근
    print("받은 JSON:", payload)
    utterance = payload["userRequest"]["utterance"]
    callback_url = payload["userRequest"].get("callbackUrl")
    print("utterance:", utterance)
    return {"ok": True, "utterance": utterance, "callbackUrl": callback_url}

# Kakao 챗봇 요청 객체 정의 (Pydantic 모델)
# userRequest 필드를 Dict[str, Any] 타입으로 정의
class KakaoRequest(BaseModel):
    userRequest: Dict[str, Any]

# 카카오 챗봇 엔드포인트
# @app.post("/aichatbot/")
# 사용자 질문을 받고, Pinecone에서 검색 후 답변 생성
# @param kakao_request: 사용자 요청 데이터
# @return: 카카오 챗봇에 응답할 JSON 형식의 데이터
@app.post("/aichatbot/")
# Kakao 챗봇 요청을 처리하는 비동기 함수
async def chat_function(kakao_request: KakaoRequest):
    # 1. Pydantic 모델을 dict로 변환 (Pydantic v2에서는 model_dump 사용 권장)
    body = kakao_request.model_dump()
    
    print(body)  # 디버깅용: 수신된 전체 요청 구조 출력

    # 2. 사용자가 입력한 문장을 추출
    prompt = body["userRequest"]["utterance"]
    #    - 작은/큰 따옴표 제거
    #    - 앞뒤 공백 제거
    prompt = prompt.replace("'", '').replace('"', '').strip()
    
    # 3. 사용자 식별자 추출 (카카오톡 user.id)
    userid = body["userRequest"]["user"]["id"]
    
    # 4. Kakao가 전달해준 콜백(Callback) URL 추출 (응답 예약용)
    callback_url = body["userRequest"].get("callbackUrl")

    print(f"Received request: prompt='{prompt}', user_id='{userid}'")
    print(f"Received request: callback_url='{callback_url}")
