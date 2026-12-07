import duckdb
import pandas as pd
import json
import re
import os

def load_excel_to_db(file_path,file_id,db_path):
    excel=pd.ExcelFile(file_path,engine="openpyxl")

    conn=duckdb.connect(db_path)

    schema={
        "file_id":file_id,
        "file_name":os.path.basename(file_path),
        "sheets":[]
    }

    try:
        conn.execute("BEGIN TRANSACTION")
        for index,sheet_name in enumerate(excel.sheet_names,start=1):
            df=pd.read_excel(excel,sheet_name=sheet_name)
            sheet_slug=re.sub(
                r"[^a-zA-Z0-9]+","_",sheet_name).strip("_").lower()

            table_name=f"f{file_id}_s{index}_{sheet_slug or 'sheet'}"

            if len(df.columns)==0:
                raise ValueError(f"Sheet {sheet_name} has no columns")

            conn.register("temp_table",df)
            
            try:
                conn.execute(
                    f'CREATE TABLE "{table_name}" AS '
                    f'SELECT * FROM temp_table'
                )

            finally:
                conn.unregister("temp_table")

            columns=conn.execute(
                f'DESCRIBE "{table_name}"'
            ).fetchall()

            column_details=[
                {
                    "column_name":col[0],
                    "data_type":col[1]
                } 
                for col in columns
                ]

            schema["sheets"].append({
                "sheet_name":sheet_name,
                "table_name":table_name,
                "row_count":len(df),
                "column_count":len(df.columns),
                "columns":column_details
            })

        conn.execute("COMMIT")


        return json.dumps(schema)

    except Exception as e:
        conn.execute("ROLLBACk")
        raise
    
    finally:
        conn.close()
        excel.close()