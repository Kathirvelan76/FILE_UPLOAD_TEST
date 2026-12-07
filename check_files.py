from fastapi import UploadFile,HTTPException
import pandas as pd
import shortuuid

async def validate_excel(file:UploadFile):
    if not file.filename:
        raise HTTPException(400,"File name not found")

    if not file.filename.lower().endswith(".xlsx") or file.filename.lower().endswith(".csv"):
        raise HTTPException(400,"Only .xlsx or .csv types are supported")

    allowed_mime_types={
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        "application/octet-stream"
    }

    if file.content_type not in allowed_mime_types:
        raise HTTPException(400,"Invalid excel MIME type")

    content=await file.read()

    if not content.startswith(b"PK"):
        raise HTTPException(400,"Invalid excel file")

    await file.seek(0)

    return content 


def inspect_excel(file_path):
    excel=pd.ExcelFile(
        file_path,
        engine="openpyxl"
    )

    workbook_details=[]

    for sheet_name in excel.sheet_names:
        df=pd.read_excel(
            excel,
            sheet_name=sheet_name,
            header=0
        )

        sheet_id=shortuuid.uuid()

        columns=[]

        for column_name in df.columns:
            dtype=str(df[column_name].dtype)
            columns.append({
                "column_name":str(column_name),
                "data_type":dtype
            })

        sheet_details={
            "sheet_id":sheet_id,
            "sheet_name":sheet_name,
            "row_count":len(df),
            "column_count":len(df.columns),
            "columns":columns
        }
        workbook_details.append(sheet_details)

    print(workbook_details)
    return workbook_details





