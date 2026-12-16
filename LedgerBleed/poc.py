# === IMPORTS === #

import os
import sys
import time
import pyotp
import requests
from pwn import log
from dotenv import load_dotenv, set_key

# === VARIABLES  === #

SECRETS = load_dotenv()

# Load env variables to local variables

URL= os.getenv("IP")
ADMIN_MAIL = os.getenv("ADMIN_MAIL")
ADMIN_PASS = os.getenv("ADMIN_PASS")

# === FUNCTIONS === #

def print_banner():
  print("""
\033[36m ██╗     ███████╗██████╗  ██████╗ ███████╗██████╗ \033[91m██████╗ ██╗     ███████╗███████╗██████╗ \033[0m
\033[36m ██║     ██╔════╝██╔══██╗██╔════╝ ██╔════╝██╔══██╗\033[91m██╔══██╗██║     ██╔════╝██╔════╝██╔══██╗\033[0m
\033[36m ██║     █████╗  ██║  ██║██║  ███╗█████╗  ██████╔╝\033[91m██████╔╝██║     █████╗  █████╗  ██║  ██║\033[0m
\033[36m ██║     ██╔══╝  ██║  ██║██║   ██║██╔══╝  ██╔══██╗\033[91m██╔══██╗██║     ██╔══╝  ██╔══╝  ██║  ██║\033[0m
\033[36m ███████╗███████╗██████╔╝╚██████╔╝███████╗██║  ██║\033[91m██████╔╝███████╗███████╗███████╗██████╔╝\033[0m
\033[36m ╚══════╝╚══════╝╚═════╝  ╚═════╝ ╚══════╝╚═╝  ╚═╝\033[91m╚═════╝ ╚══════╝╚══════╝╚══════╝╚═════╝ \033[0m

                                    \033[95mdesigned by foxploit\033[0m
  """)

def admin_login():
  tokens = []
  admin_progress = log.progress("Trying login on admin account")
  time.sleep(1)
  admin_session = requests.Session()
  r      = admin_session.post(f"http://{URL}:8080/api/login", json={"email": f"{ADMIN_MAIL}", "password": f"{ADMIN_PASS}"})
  if r.status_code == 200:
    csrf = admin_session.cookies.get("gtx_csrf")
    jwt  = admin_session.cookies.get("gtx_session")
    if csrf != None and jwt != None:
      tokens.append(jwt)
      tokens.append(csrf)
      admin_progress.success("\033[92mAdmin Tokens were obtained\033[0m")
    else:
      admin_progress.failure("No Tokens were obtained")
      sys.exit(1)
  else:
    if "MFA_REQUIRED" in r.text:
      TOTP_CODE = os.getenv("TOTP_CODE")
      r           = admin_session.post(f"http://{URL}:8080/api/login", json={"email": f"{ADMIN_MAIL}", "password": f"{ADMIN_PASS}", "totp_code": f"{pyotp.TOTP(TOTP_CODE).now()}"}) # type: ignore
      if r.status_code == 200:
        csrf = admin_session.cookies.get("gtx_csrf")
        jwt  = admin_session.cookies.get("gtx_session")
        if csrf != None and jwt != None:
          tokens.append(jwt)
          tokens.append(csrf)
          admin_progress.success("\033[92mAdmin Tokens were obtained\033[0m")
        else:
          admin_progress.failure("No Tokens were obtained")
          sys.exit(1)
      else:
        admin_progress.failure("Login on admin account failed")
        sys.exit(1)
    else:
      admin_progress.failure("Login on admin account failed")
      sys.exit(1)
  return admin_session, tokens

def create_test_user(admin_session, tokens):
  create_process = log.progress("Creating Auditor Role user")
  time.sleep(1)
  if os.getenv("TOTP") != 'True':
    totp_r = admin_session.post(f"http://{URL}:8080/api/mfa/setup", json={}, headers={"X-CSRF-Token": f"{tokens[1]}"})
    data   = totp_r.json()
    secret = data["secret"]
    set_key("LedgerBleed/.env", "TOTP", f"True")
    os.environ["TOTP"] = "True"
    set_key("LedgerBleed/.env", "TOTP_CODE", f"{secret}")
    os.environ["TOTP_CODE"] = secret
    code   = pyotp.TOTP(secret).now() # type: ignore
    admin_session.post(f"http://{URL}:8080/api/mfa/enable", json={"code": f"{code}"}, headers={"X-CSRF-Token": f"{tokens[1]}"})
    admin_session, tokens = admin_login()
  def check_user_status():
    is_user_created = False
    user_cr = admin_session.get(f"http://{URL}:8080/api/users", headers={"X-CSRF-Token": f"{tokens[1]}"})
    data = user_cr.json()
    for i in range(-1, len(data)):
      if data[i]["email"] == "ledgerbleed@ledgerbleed.com":
        is_user_created = True
        create_process.success("\033[92mUser LedgerBleed was created successfully\033[0m")
        break
    return is_user_created
  if check_user_status() != True:
    admin_session.post(f"http://{URL}:8080/api/users", json={"display_name": "LedgerBleed", "email": "LedgerBleed@LedgerBleed.com", "password": f"{ADMIN_PASS}", "role": "auditor"}, headers={"X-CSRF-Token": f"{tokens[1]}"})
    if check_user_status() != True:
      create_process.failure("Auditor Role user was not created")
      sys.exit(1)

def create_poc_users(admin_session, tokens):
  create_process = log.progress("Creating PoC users")
  time.sleep(1)
  if os.getenv("TOTP") != 'True':
    totp_r = admin_session.post(f"http://{URL}:8080/api/mfa/setup", json={}, headers={"X-CSRF-Token": f"{tokens[1]}"})
    data   = totp_r.json()
    secret = data["secret"]
    set_key("LedgerBleed/.env", "TOTP", f"True")
    os.environ["TOTP"] = "True"
    set_key("LedgerBleed/.env", "TOTP_CODE", f"{secret}")
    os.environ["TOTP_CODE"] = secret
    code   = pyotp.TOTP(secret).now() # type: ignore
    admin_session.post(f"http://{URL}:8080/api/mfa/enable", json={"code": f"{code}"}, headers={"X-CSRF-Token": f"{tokens[1]}"})
    admin_session, tokens = admin_login()
  def check_user_status(p):
    is_user_created = False
    user_cr = admin_session.get(f"http://{URL}:8080/api/users", headers={"X-CSRF-Token": f"{tokens[1]}"})
    data = user_cr.json()
    for i in range(-1, len(data)):
      if data[i]["email"] == f"poc-{p}@poc-{p}.com":
        is_user_created = True
        break
    return is_user_created
  if check_user_status(1) != True:
    admin_session.post(f"http://{URL}:8080/api/users", json={"display_name": "PoC-1", "email": "PoC-1@PoC-1.com", "password": f"{ADMIN_PASS}", "role": "trader"}, headers={"X-CSRF-Token": f"{tokens[1]}"})
    if check_user_status(1) != True:
      create_process.failure("PoC-1 user was not created")
      sys.exit(1)
  if check_user_status(2) != True:
    admin_session.post(f"http://{URL}:8080/api/users", json={"display_name": "PoC-2", "email": "PoC-2@PoC-2.com", "password": f"{ADMIN_PASS}", "role": "trader"}, headers={"X-CSRF-Token": f"{tokens[1]}"})
    if check_user_status(2) != True:
      create_process.failure("PoC-2 user was not created")
      sys.exit(1)
  create_process.success(f"\033[92m PoC Users (PoC-1 & PoC-2) were created successfully\033[0m")

def Ledger_Bleed_setup():
  ledger = log.progress("Executing PoC enviroment setup")

  # PoC 1 Trader Role Setup

  PoC_1_tokens = []
  PoC_1_session  = requests.Session()
  PoC_1_session.post(f"http://{URL}:8080/api/login", json={"email": "PoC-1@PoC-1.com", "password": f"{ADMIN_PASS}"})
  csrf = PoC_1_session.cookies.get("gtx_csrf")
  jwt  = PoC_1_session.cookies.get("gtx_session")
  PoC_1_tokens.append(jwt)
  PoC_1_tokens.append(csrf)

  # PoC 2 Trader Role Setup

  PoC_2_tokens = []
  PoC_2_session  = requests. Session()
  PoC_2_session.post(f"http://{URL}:8080/api/login", json={"email": "PoC-2@PoC-2.com", "password": f"{ADMIN_PASS}"})
  csrf = PoC_2_session.cookies.get("gtx_csrf")
  jwt  = PoC_2_session.cookies.get("gtx_session")
  PoC_2_tokens.append(jwt)
  PoC_2_tokens.append(csrf)


if __name__ == "__main__":
  print_banner()
  admin_session, tokens = admin_login()
  create_test_user(admin_session, tokens)
  create_poc_users(admin_session, tokens)
