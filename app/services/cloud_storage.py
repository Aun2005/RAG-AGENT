import os
from pathlib import Path

from dotenv import load_dotenv
from supabase import create_client


APP_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(APP_ROOT.parent / ".env")


class SupabaseStorage:

    def __init__(self):

        url = os.getenv("SUPABASE_URL")
        secret = os.getenv("SUPABASE_SECRET_KEY")

        if not url or not secret:
            raise RuntimeError(
                "Supabase environment settings are missing."
            )

        self.client = create_client(url, secret)

        self.bucket = self.client.storage.from_(
            os.getenv("SUPABASE_BUCKET", "nexus-pdfs")
        )

    def upload_file(self, local_path, remote_path, content_type):

        with open(local_path, "rb") as file:

            return self.bucket.upload(
                path=remote_path,
                file=file,
                file_options={
                    "content-type": content_type,
                    "upsert": "true"
                }
            )

    def download_file(self, remote_path, local_path):

        data = self.bucket.download(remote_path)

        destination = Path(local_path)
        destination.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        destination.write_bytes(data)

        return True

    def delete_file(self, remote_path):

        return self.bucket.remove([remote_path])

    def list_files(self, folder=""):

        return self.bucket.list(folder)