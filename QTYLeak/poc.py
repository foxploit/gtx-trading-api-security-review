# === IMPORTS === #

import os
import sys
import time
import pyotp
import requests
from pwn import log
from dotenv import load_dotenv, unset_key

# === VARIABLES === #

SECRETS = load_dotenv()

# Load env variables to local variables

URL= os.getenv("IP")
ADMIN_MAIL = os.getenv("ADMIN_MAIL")
ADMIN_PASS = os.getenv("ADMIN_PASS")

# === FUNCTIONS === #

def print_banner():
  print("""
\033[33m  ██████╗ ████████╗██╗   ██╗\033[31m██╗     ███████╗ █████╗ ██╗  ██╗\033[0m
\033[33m ██╔═══██╗╚══██╔══╝╚██╗ ██╔╝\033[31m██║     ██╔════╝██╔══██╗██║ ██╔╝\033[0m
\033[33m ██║   ██║   ██║    ╚████╔╝ \033[31m██║     █████╗  ███████║█████╔╝ \033[0m
\033[33m ██║▄▄ ██║   ██║     ╚██╔╝  \033[31m██║     ██╔══╝  ██╔══██║██╔═██╗ \033[0m
\033[33m ╚██████╔╝   ██║      ██║   \033[31m███████╗███████╗██║  ██║██║  ██╗\033[0m
\033[33m  ╚══▀▀═╝    ╚═╝      ╚═╝   \033[31m╚══════╝╚══════╝╚═╝  ╚═╝╚═╝  ╚═╝\033[0m

                \033[95mdesigned by foxploit\033[0m
  """)
  pass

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

if __name__ == "__main__":
  try:
    print_banner()
  except (KeyError, TypeError):
    log.failure("Previous .env key are present on .env file, the programm will proceed to clean them")
    for k in ("TOTP", "TOTP_CODE"):
        unset_key("LedgerBleed/.env", k)
        os.environ.pop(k, None)
    time.sleep(1)
    SECRETS = load_dotenv()
    time.sleep(1)
