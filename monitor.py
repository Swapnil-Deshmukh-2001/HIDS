import os
os.environ["HUGGING_FACE_HUB_TOKEN"] = ".."
import threading
import time
from pathlib import Path
# from langchain.chains import LLMChain
from langchain_core.prompts import PromptTemplate
from langchain_huggingface import HuggingFacePipeline
import logging
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import pytz

# pyright: reportPrivateUsage=false

#new import:
from langchain.chains import RetrievalQA
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain.docstore.document import Document
from typing import List

import sqlite3
print("version123",sqlite3.sqlite_version)


embedding_model = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")  # Light, fast

# log_entries: List[Document]  = []
# with open("logs/auth.log", "r") as f:
#     for line in f:
#         log_entries.append(Document(page_content=line.strip())) # type: ignore
log_entries: List[Document] = [
    Document(page_content=line.strip())
    for line in open("logs/auth.log", "r")
]

# Create Chroma vector store
vectordb = Chroma.from_documents( # pyright: ignore[reportUnknownMemberType]
    log_entries, embedding_model, persist_directory="vector_db") 

# vectordb.persist() # type: ignore

# ⬇️ Create retriever and load vector DB
retriever = Chroma(
    persist_directory="vector_db",
    embedding_function=embedding_model
).as_retriever()

# ⬇️ Create HF pipeline only once
llm_pipeline = HuggingFacePipeline.from_model_id( # type: ignore
    model_id="gpt2",
    task="text-generation",
    pipeline_kwargs={"max_new_tokens": 100},
)
with open("prompt_template.txt", "r") as f:
    template_str = f.read()

# 🔽 Create PromptTemplate with dynamic content
rag_prompt = PromptTemplate(
    input_variables=["context", "query"],
    template=template_str
)

rag_chain = RetrievalQA.from_chain_type(
    llm=llm_pipeline,
    retriever=retriever,
    chain_type="stuff",
    chain_type_kwargs={"prompt": rag_prompt},
    return_source_documents=True
)

from crud import(
    _insert_into_suspicious_log
)

# def build_prompt(log_line: str):
#     with open("prompt_template.txt", "r") as f:
#         template = f.read()
#     return template.replace("{{log_line}}", log_line.strip())

# Function to call Hugging Face 

def query_huggingface(line: str): # earlier prompt was param
    output = rag_chain.invoke({"query": line})  # line is passed as {question}
    print("log123", line)
    print("rag_output", output)
    result= output["result"]
    return result.strip()
    

    # # Create a LangChain pipeline
    # hf = HuggingFacePipeline.from_model_id( # type: ignore
    #     # model_id="mistralai/Mistral-7B-v0.1",
    #     model_id="gpt2",
    #     task="text-generation",
    #     pipeline_kwargs={"max_new_tokens": 100},
    # )

    # chain = LLMChain(
    #     llm=hf,
    #     prompt=PromptTemplate(template=prompt, input_variables=[]),
    # )

    # # Run the chain
    # result = chain.run({})
    # return result.strip()

def run_logger():
    # Create a logger
    logger = logging.getLogger('auth_logger')
    logger.setLevel(logging.INFO)

    # Create a file handler
    file_handler = logging.FileHandler(r'logs\auth.log')
    file_handler.setLevel(logging.INFO)

    # Create a console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)

    # Create a formatter and attach it to the handlers
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    import os
    import time

    while True:
        # Get the current time
        current_time = time.strftime("%Y-%m-%d %H:%M:%S")

        # Log a message
        logger.info(f"System log entry at {current_time}")
        print(f"Logged message at {current_time}")  # Add this print statement

        # Simulate some system activity
        logger.info(f"User {os.getlogin()} logged in")
        print(f"Logged user login at {current_time}")  # Add this print statement

        # Wait for 5 seconds before logging again
        time.sleep(5)

def monitor_log(log_path: str):
    print(f"Watching: {log_path}")
    with open(log_path, "r") as f:
        f.seek(0)  # Move to end of file
        while True:
            line = f.readline()
            if not line:
                time.sleep(0.5)
                continue
            # prompt = build_prompt(line)
            result = query_huggingface(line)
            print("\nnew log\n")
            # print(f"[LOG] {line.strip()} => [CLASSIFICATION] {result}")
            if "SUSPICIOUS" in result.upper():
                print("⚠️ ALERT: Suspicious activity detected!")
                database="postgres"
                user="postgres"
                password="admin"
                host="localhost"
                port="5432"
                engine = create_engine(f"postgresql+psycopg://{user}:{password}@{host}:{port}/{database}")
                session_scope = sessionmaker(bind=engine)
                with session_scope() as session:
                    ist = pytz.timezone("Asia/Kolkata")
                    current_time = datetime.now(ist).isoformat()
                    _insert_into_suspicious_log(
                        session=session, log=line, type="Suspicious", msg=result, creation_date_time=current_time
                    )

if __name__ == "__main__":
    log_file = Path("logs/auth.log")
    if not log_file.exists():
        print("No log file found. Create logs/auth.log first.")
    else:
        logger_thread = threading.Thread(target=run_logger)
        monitor_thread = threading.Thread(target=monitor_log, args=(str(log_file),))

        logger_thread.start()
        monitor_thread.start()

        logger_thread.join()
        monitor_thread.join()
