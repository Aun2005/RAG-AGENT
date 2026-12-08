
import os
import json
from pathlib import Path

import firebase_admin
from firebase_admin import credentials, auth

from dotenv import load_dotenv
from fastapi import HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials


# Load local environment variables
PROJECT_ROOT = Path(__file__).resolve().parents[3]
load_dotenv(PROJECT_ROOT / ".env")


# Initialize Firebase Admin only once
if not firebase_admin._apps:

    service_account_json = os.getenv(
        "FIREBASE_SERVICE_ACCOUNT_JSON"
    )

    service_account_path = os.getenv(
        "FIREBASE_SERVICE_ACCOUNT_PATH"
    )

    if service_account_json:
        try:
            service_account_info = json.loads(
                service_account_json
            )
            credential = credentials.Certificate(
                service_account_info
            )
        except (ValueError, TypeError):
            raise RuntimeError(
                "Firebase service account JSON environment variable is invalid."
            )

    elif service_account_path:
        if not Path(service_account_path).is_file():
            raise RuntimeError(
                "Firebase service account JSON file was not found."
            )

        credential = credentials.Certificate(
            service_account_path
        )

    else:
        raise RuntimeError(
            "Firebase service account credentials are missing."
        )

    firebase_admin.initialize_app(credential)


# Bearer token authentication
security = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Authentication required."
        )

    try:
        decoded_token = auth.verify_id_token(
            credentials.credentials
        )

        return {
            "uid": decoded_token["uid"],
            "email": decoded_token.get("email")
        }

    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired authentication token."
        )
