# python -m uvicorn test_file_upload.upload_files:app --host 127.0.0.1 --port 7095 --reload
from fastapi import UploadFile,File,FastAPI,HTTPException
from pathlib import Path
from .check_files import inspect_excel, validate_excel
import uuid
import os
import duckdb
from .files2db import load_excel_to_db


# 
# dwd
# dwd
# duckdbdd
# whiledwd




API_URL="http://40.80.94.144:7077/api/GetMethod/GetFileDetails"

app=FastAPI()

STORAGE_PATH=Path(r"C:\Users\powerbiadmin\Kathirvelan\AI_Files")

@app.get("/")
def home():
    return {"message":"Home Page"}

@app.post("/api/v1/projects/upload_files")
async def upload_excel(user_Id:int,project_Id:int,file:UploadFile=File(...)):

    content=await validate_excel(file)

    file_id=uuid.uuid4().hex

    file_name=file.filename()
    # Try to get the suitable file id 
    user_folder=STORAGE_PATH/f"USER_{user_Id}"
    files_folder=user_folder/f"PROJECT_{project_Id}/Files"
    db_folder=user_folder/f"PROJECT_{project_Id}/Database"

    files_folder.mkdir(parents=True,exist_ok=True)
    db_folder.mkdir(parents=True,exist_ok=True)

    db_path=os.path.join(db_folder,f"User_{user_Id}_Project_{project_Id}.duckdb")
    file_path=files_folder/f"{file_id}.xlsx"

    file_path.write_bytes(content)

    try:
        workbook_details=inspect_excel(file_path)
        conn=duckdb.connect(db_path)
        conn.close()

        file_details=load_excel_to_db(file_path,file_id,db_path)

    except Exception as e:
        file_path.unlink(missing_ok=True)
        raise HTTPException(status_code=400,detail=f"Unable to process file. {str(e)}")

    return file_details