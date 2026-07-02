import os
import json
import gspread
import pandas as pd
from pathlib import Path
from google.oauth2.service_account import Credentials as ServiceAccountCredentials
from google.oauth2.credentials import Credentials as UserCredentials


# ---------------------------------------------------------------------------
# Helper to load credentials
# ---------------------------------------------------------------------------
def get_gspread_client(auth_dir: Path = Path("auth")):

    scopes = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive",
    ]

    service_account_path = auth_dir / "service_account.json"
    token_path = auth_dir / ".gspread-token.json"

    # -----------------------------
    # 1. Service account login
    # -----------------------------
    if service_account_path.is_file():
        try:
            creds = ServiceAccountCredentials.from_service_account_file(
                str(service_account_path),
                scopes=scopes
            )
            return gspread.authorize(creds)

        except Exception as e:
            from google.auth.exceptions import RefreshError

            if isinstance(e, RefreshError):

                if token_path.is_file():
                    with open(token_path, "r", encoding="utf-8") as f:
                        token_info = json.load(f)

                    creds = UserCredentials.from_authorized_user_info(
                        token_info,
                        scopes=scopes
                    )
                    return gspread.authorize(creds)

                raise RuntimeError(
                    "Service account invalid and no OAuth token found. "
                    "Recreate service_account.json."
                ) from e

            raise

    # -----------------------------
    # 2. OAuth token fallback
    # -----------------------------
    if token_path.is_file():
        with open(token_path, "r", encoding="utf-8") as f:
            token_info = json.load(f)

        creds = UserCredentials.from_authorized_user_info(
            token_info,
            scopes=scopes
        )
        return gspread.authorize(creds)

    # -----------------------------
    # 3. No credentials
    # -----------------------------
    raise FileNotFoundError(
        "Missing credentials in auth/. Add service_account.json or generate OAuth token."
    )


# ---------------------------------------------------------------------------
# READ SHEET (FIXED - THIS WAS MISSING)
# ---------------------------------------------------------------------------
def read_sheet(sheet_id: str, worksheet_name: str = "Results"):
    client = get_gspread_client()
    sheet = client.open_by_key(sheet_id)

    ws = sheet.worksheet(worksheet_name)

    data = ws.get_all_records()

    return pd.DataFrame(data)


# ---------------------------------------------------------------------------
# WRITE RESULTS
# ---------------------------------------------------------------------------
def write_results(sheet_id: str, df, worksheet_name: str = "Results"):
    from google.auth.exceptions import RefreshError

    try:
        client = get_gspread_client()
        sheet = client.open_by_key(sheet_id)

        try:
            sheet.del_worksheet(sheet.worksheet(worksheet_name))
        except Exception:
            pass

        ws = sheet.add_worksheet(
            title=worksheet_name,
            rows=str(len(df) + 10),
            cols=str(len(df.columns) + 5),
        )

        values = [df.columns.tolist()] + df.values.tolist()
        ws.update("A1", values)

        return ws

    except (RefreshError, RuntimeError):
        # fallback to local CSV
        fallback_path = os.path.join(
            os.path.dirname(__file__),
            "data",
            "results_output.csv"
        )

        print("Google auth failed; writing locally at:", fallback_path)
        df.to_csv(fallback_path, index=False)
        return None


# ---------------------------------------------------------------------------
# CLI / DEBUG MODE
# ---------------------------------------------------------------------------
if __name__ == "__main__":

    import argparse
    import sys
    from google_auth_oauthlib.flow import InstalledAppFlow

    parser = argparse.ArgumentParser()
    parser.add_argument("--sheet-id")
    parser.add_argument("--list-sheets", action="store_true")
    parser.add_argument("--auth", action="store_true")
    args = parser.parse_args()

    scopes = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive",
    ]

    # ---------------- OAuth setup ----------------
    if args.auth:

        flow = InstalledAppFlow.from_client_secrets_file(
            str(Path("auth") / "client_secret.json"),
            scopes=scopes
        )

        creds = flow.run_local_server(port=0)

        token_path = Path("auth") / ".gspread-token.json"
        with open(token_path, "w", encoding="utf-8") as f:
            json.dump({
                "token": creds.token,
                "refresh_token": creds.refresh_token,
                "token_uri": creds.token_uri,
                "client_id": creds.client_id,
                "client_secret": creds.client_secret,
                "scopes": creds.scopes,
            }, f, indent=2)

        print("OAuth token saved:", token_path)
        sys.exit(0)

    # ---------------- list sheets ----------------
    if args.list_sheets:
        if not args.sheet_id:
            print("--sheet-id required")
            sys.exit(1)

        client = get_gspread_client()
        sheet = client.open_by_key(args.sheet_id)

        print("Sheets:")
        for ws in sheet.worksheets():
            print("-", ws.title)