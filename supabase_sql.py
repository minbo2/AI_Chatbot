import os
from dotenv import load_dotenv
from supabase import create_client, Client      # PostgreSQL(DB)

load_dotenv() 

# PostgreDB 사용 연결
supabase_url = os.getenv("SUPABASE_URL")
supabase_key = os.getenv("SUPABASE_KEY")
supabase: Client = create_client(supabase_url, supabase_key)

# 사용자 정보를 가져오는 함수
async def get_user_info(user_id):
    response = supabase.table("users").select("*").eq("user_id", user_id).execute()
    if response.data:
        return response.data
    return None

# DB로부터 이전 질문 읽기
async def get_requests(prompt):
<<<<<<< HEAD
    response = supabase.table("prompt_tbl").select("prompt, response").limit(30).execute()
=======
    response = supabase.table("prompt").select("id, request, begin_time").gte("id", id).limit(30).execute()
>>>>>>> master
    questions = ""

    if response and response.data:
        data = response.data
        for row in data:
<<<<<<< HEAD
            if not row["prompt"].startswith( "http" ):
                questions += f"{row['prompt']}, {row['response']}\n"
=======
            if not row["request"].startswith( "http" ):
                formatted_time = row['begin_time'][5:16]  # YYYY-MM-DD HH:MM -> MM-DD HH:MM
                questions += f"{row['id']}, {row['request']}({formatted_time})\n"
>>>>>>> master

        return questions
    

def save_to_databasee(data_to_insert):
    try:
<<<<<<< HEAD
      response = supabase.table("prompt_tbl").insert(data_to_insert).execute()
=======
      response = supabase.table("prompt").insert(data_to_insert).execute()
>>>>>>> master

    except Exception as e:
      error_message = str(e)
      print( error_message )  
