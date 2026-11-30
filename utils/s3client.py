import os 
import boto3
import io
import pandas as pd
from flask import current_app

class S3Client:
    def __init__(self):
 
        self.AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")
        self.AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
        self.AWS_REGION = os.getenv("AWS_REGION")
        self.S3_BUCKET_NAME = os.getenv("S3_BUCKET_NAME")
        
        self.s3_client = boto3.client(
            "s3",
            region_name=self.AWS_REGION,
            aws_access_key_id=self.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=self.AWS_SECRET_ACCESS_KEY,
        )
        
        base_folder = "IN"
        subfolder = "PWC"
        self.target_folder = f"{base_folder}/{subfolder}" 
 

    def list_files_in_folder(self, folder_name = None) -> list:
        try:
            if folder_name:

                if not folder_name.endswith('/'):
                    folder_name += '/'
                
                response = self.s3_client.list_objects_v2(
                    Bucket=self.S3_BUCKET_NAME,
                    Prefix=folder_name,
                    Delimiter='/'
                )
            else:
                response = self.s3_client.list_objects_v2(
                    Bucket=self.S3_BUCKET_NAME
                )

 
            if 'Contents' in response:
                return [item['Key'] for item in response['Contents']]
            else:
                return []
 
        except Exception as e:
            raise Exception(f"An error occurred while listing files: {e}")
        
    def download_file_from_s3(
        self,
        folder_name: str,
        file_name: str,
        use_current_path: bool = True,
        destination_path: str | None = None
        
    ):

        if not self.s3_client:
            raise Exception("S3 client not initialized")

        file_key = f"{folder_name}/{file_name}".strip("/") if folder_name.strip()!= "" else file_name 

        if use_current_path or not destination_path:
            local_dir = os.getcwd()
        else:
            local_dir = os.path.abspath(destination_path)
            os.makedirs(local_dir, exist_ok=True) 

        local_path = os.path.join(local_dir, file_name)

        current_app.logger.info(f"Downloading s3://{self.S3_BUCKET_NAME}/{file_key} -> {local_path}")
        self.s3_client.download_file(self.S3_BUCKET_NAME, file_key, local_path)

        current_app.logger.info(f"File named s3://{self.S3_BUCKET_NAME}/{file_key} downloaded in {local_path} successfully.")
    
    

    def download_file_from_s3_into_memory(
        self,
        folder_name: str,
        file_name: str,
        use_current_path: bool = True,
        destination_path: str | None = None
        
    ):

        if not self.s3_client:
            raise Exception("S3 client not initialized")

        file_key = f"{folder_name}/{file_name}".strip("/") if folder_name.strip()!= "" else file_name 

        file_buffer = io.BytesIO()

        current_app.logger.info(f"Downloading s3://{self.S3_BUCKET_NAME}/{file_key} -> BytesIO")
        self.s3_client.download_fileobj(self.S3_BUCKET_NAME, file_key, file_buffer)

        current_app.logger.info(f"File named s3://{self.S3_BUCKET_NAME}/{file_key} downloaded in BytesIO successfully.")

        file_buffer.seek(0)

        return file_buffer
    



    def upload_dataframe_as_csv_to_s3(
        self,
        df: pd.DataFrame,
        file_name: str,
        s3_folder: str | None = None,
        sheet_name: str = "Sheet1",
        index: bool = False,
        encoding: str = "utf-8"
    ):
        """
        Upload a pandas DataFrame to S3 as an Excel file (in-memory).

        :param df: Pandas DataFrame
        :param file_name: Output Excel file name (e.g. report.xlsx)
        :param s3_folder: Optional S3 folder (defaults to self.target_folder)
        :param sheet_name: Excel sheet name
        :param index: Whether to include DataFrame index
        """

        if not self.s3_client:
            raise Exception("S3 client not initialized")
        
        target_folder = s3_folder or self.target_folder

        if not target_folder.endswith("/"):
            target_folder += "/"

        s3_key = f"{target_folder}{file_name}"

        csv_buffer = io.StringIO()
        df.to_csv(csv_buffer,
                  sep=";",
                  index=index,
                  encoding=encoding)
        csv_buffer.seek(0)


        try:
            current_app.logger.info(f"Uploading DataFrame -> s3://{self.S3_BUCKET_NAME}/{s3_key}")

            self.s3_client.put_object(
                Bucket=self.S3_BUCKET_NAME,
                Key=s3_key,
                Body=csv_buffer.getvalue(),
                ContentType="text/csv"
            )

            current_app.logger.info(f"Upload successful: s3://{self.S3_BUCKET_NAME}/{s3_key}")

        except Exception as e:
            raise Exception(f"Failed to upload DataFrame to S3: {e}")
        
    def store_df_as_csv_with_params(self, folder_name: str, file_name: str, df: pd.DataFrame, **csv_kwargs):

        try:
            if not self.s3_client:
                raise Exception("S3 client not initialized")

            if folder_name and not folder_name.endswith("/"):
                folder_name += "/"

            s3_key = f"{folder_name}{file_name}"

            csv_buffer = io.StringIO()
            default_csv_kwargs = {
                "index": False,
                "sep": ";",
                "decimal": ",",
            }
            default_csv_kwargs.update(csv_kwargs)
            df.to_csv(csv_buffer, **default_csv_kwargs )

            self.s3_client.put_object(
                Bucket=self.S3_BUCKET_NAME,
                Key=s3_key,
                Body=csv_buffer.getvalue(),
                ContentType="text/csv"
            )

            current_app.logger.info(f"DataFrame stored successfully in S3 at {s3_key}")
            return s3_key

        except Exception as e:
            current_app.logger.error(f"An error occurred while storing DataFrame as CSV: {e}")
            raise Exception(f"An error occurred while storing DataFrame as CSV: {e}")
        