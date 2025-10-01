# 
# 제목: 텍스트 임베딩()
# 설명: 텍스트 파일을 OpenAI로 임베딩해 pinecone에 저장
# 
# python -m venv venv
# Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
# .\venv\Scripts\Activate.ps1
# pip install --upgrade pip (오류 시, python.exe -m pip install --upgrade pip)
# 1. pip install openai
# 2. pip install pinecone
# 3. pip install -U langchain langchain-community
# 4. pip install langchain-openai
# 5. pip install tiktoken
#
# pip list  (모든 설치된 패키지 목록 확인)
#
from dotenv import load_dotenv
import os
from openai import OpenAI
from pinecone import Pinecone, ServerlessSpec
import time
from langchain_community.document_loaders import DirectoryLoader, PyMuPDFLoader, TextLoader
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.docstore.document import Document
import re
import tiktoken
import zipfile
from datetime import datetime

# text-embedding-ada-002, text-embedding-3-small(Dimensions: 1536), text-embedding-3-large
def count_tokens(text: str, model: str = "text-embedding-3-small") -> int:
    # 모델에 맞는 인코더를 불러옵니다
    encoding = tiktoken.encoding_for_model(model)
    
    # 텍스트를 토큰으로 인코딩합니다
    tokens = encoding.encode(text)
    
    # 토큰의 수를 반환합니다
    return len(tokens)

#
# 문서를 읽기 위한 커스텀 클래스 생성
#
# 커스터마이즈된 TextLoader 클래스
class CustomTextLoader:
    def __init__(self, file_path):
        self.file_path = file_path

    def load2(self):
        with open(self.file_path, 'r', encoding='utf-8') as f:
            text = f.read()
        return [Document(page_content=text, metadata={"source": self.file_path})]

    def load(self):
        encodings = ['utf-8', 'cp949', 'cp1252', 'ansi']  # 다양한 인코딩 시도
        for encoding in encodings:
            try:
                with open(self.file_path, 'r', encoding=encoding) as f:
                    text = f.read()
                    # print( encoding )
                    if encoding == 'cp949':
                        text = text.encode('utf-8').decode('utf-8')
                return [Document(page_content=text, metadata={"source": self.file_path})]
            except UnicodeDecodeError:
                continue  # 다음 인코딩 시도
        raise UnicodeDecodeError(f"Failed to decode {self.filepath} with known encodings.")

    def lazy_load(self):
        return self.load()

# 환경 변수 읽기
load_dotenv()

# Pinecone 객체 생성
<<<<<<< HEAD
pinecone_api_key = os.getenv("PINECONE_API_KEY")
pc = Pinecone(api_key=pinecone_api_key)

# ChatGPT API Key
open_api_key = os.getenv('OPENAI_API_KEY')
#OpenAI 객체 생성
openai_client = OpenAI(api_key=open_api_key)

TXT_PATH  = 'C:/dev/aichatbot/DOC/'
=======
pinecone_api_key = os.getenv("PINECONE_API_EDU_KEY")
pc = Pinecone(api_key=pinecone_api_key)

# ChatGPT API Key
open_api_key = os.getenv('OPENAI_API_EDU_KEY')
#OpenAI 객체 생성
openai_client = OpenAI(api_key=open_api_key)

TXT_PATH  = 'C:/chatbot/DOC/'
>>>>>>> master
# TXT_PATH에서 모든 ZIP 파일 검색
zip_files = [f for f in os.listdir(TXT_PATH) if f.endswith('.zip')]

if zip_files:
    for zip_file in zip_files:
        ZIP_PATH = os.path.join(TXT_PATH, zip_file)
        
        # ZIP 파일 열기 및 압축 해제
        with zipfile.ZipFile(ZIP_PATH, 'r') as zip_ref:
            zip_ref.extractall(TXT_PATH)
        
        print(f'ZIP 파일 {ZIP_PATH}의 압축이 {TXT_PATH} 경로에 성공적으로 해제되었습니다.')
else:
    print('ZIP 파일을 찾을 수 없습니다.')

#
# 기본적으로, 임베딩 벡터의 길이는 
# text-embedding-3-small 모델의 경우 1536
# text-embedding-3-large 모델의 경우 3072    
# Create or connect to a Pinecone index
index_name = 'myindex'  # Pinecone 인덱스 이름
dimension = 1536  # the dimension of your vectors(Pinecone)

# commecialbuilding Indexes 생성
# if index_name not in pc.list_indexes().names():
#     pc.create_index(
#         name=index_name,
#         dimension=1536,
#         metric='euclidean',
#         spec=ServerlessSpec(
#             cloud='aws',
#             region='us-west-2'
#         )
#     )

# Connect to the index (Pinecone)
index = pc.Index(index_name)  
# pinecone_index_stats = index.describe_index_stats()
# embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

txt_loader = DirectoryLoader(TXT_PATH, glob='*.txt', loader_cls=CustomTextLoader)

# [
#     Document(page_content="파일1 내용...", metadata={...}),
#     Document(page_content="파일2 내용...", metadata={...}),
#     ...
# ] Document 객체 리스트로 TXT 모든 내용 읽기
txt_contents  = txt_loader.load()

for i, doc in enumerate(txt_contents):

    text = doc.page_content
    filepath = doc.metadata['source']
    filename = os.path.basename(filepath)
    name_part = filename.split('.')[0]
    part1, part2 = name_part.split('-')
    part2 = int(part2)

    # Embedding
    vector4pinecone = openai_client.embeddings.create(input=text, model='text-embedding-3-small').data[0].embedding

    # Pinecone에 저장
    index.upsert( [(
                    f"{part1}-{part2}", 
                    vector4pinecone,                    
                    { 
                    "file1"    :  f"{part1}",            # 파일명 A01-001에서 A01
                    "file2"    :  f"{part2}",            # 파일명 A01-001에서 001
                    "keywords" :  f"",                   # 향후 사용을 위해 예약함
                    "kind"     :  1,                     # 1은 법령
                    "datetime" :  datetime.now().isoformat(),
                    "contents" :  f"[{text}", # 문서 내용
                    }
                )] )

    print( f"VECTOR: NORMAL: {part1}-{part2}" )