# === IMPORTS === #

import os
import sys
import requests
from pwn import log
from dotenv import load_dotenv

# === VARIABLES === #

SECRETS = load_dotenv()

# Load env variables to local variables

URL= os.getenv("IP")
ADMIN_MAIL = os.getenv("ADMIN_MAIL")
ADMIN_PASS = os.getenv("ADMIN_PASS")

# === FUNCTIONS === #

def print_banner():
  print("""
 █████╗ ██████╗  ██████╗  ██████╗ ███╗   ██╗███████╗██╗      ██████╗  ██████╗ ██████╗
██╔══██╗██╔══██╗██╔════╝ ██╔═══██╗████╗  ██║██╔════╝██║     ██╔═══██╗██╔═══██╗██╔══██╗
███████║██████╔╝██║  ███╗██║   ██║██╔██╗ ██║█████╗  ██║     ██║   ██║██║   ██║██║  ██║
██╔══██║██╔══██╗██║   ██║██║   ██║██║╚██╗██║██╔══╝  ██║     ██║   ██║██║   ██║██║  ██║
██║  ██║██║  ██║╚██████╔╝╚██████╔╝██║ ╚████║██║     ███████╗╚██████╔╝╚██████╔╝██████╔╝
╚═╝  ╚═╝╚═╝  ╚═╝ ╚═════╝  ╚═════╝ ╚═╝  ╚═══╝╚═╝     ╚══════╝ ╚═════╝  ╚═════╝ ╚═════╝

                              designed by foxploit
  """)

def admin_login():
  tokens = []
  admin_progress = log.progress("Trying login on admin account")
  admin_session = requests.Session()
  r      = admin_session.post(f"http://{URL}:8080/api/login", json={"email": f"{ADMIN_MAIL}", "password": f"{ADMIN_PASS}"})
  if r.status_code == 200:
    csrf = admin_session.cookies.get("gtx_csrf")
    jwt  = admin_session.cookies.get("gtx_session")
    if csrf != None and jwt != None:
      tokens.append(jwt)
      tokens.append(csrf)
      admin_progress.success("Tokens were obtained")
    else:
      admin_progress.failure("No Tokens were obtained")
      sys.exit(1)
  else:
    admin_progress.failure("Login on admin account failed")
    sys.exit(1)
  return admin_session, tokens

def create_test_user(admin_session, tokens):
  create_process = log.progress("Creating Auditor role test user")


if __name__ == "__main__":
  print_banner()
  admin_session, tokens = admin_login()
  create_test_user(admin_session, tokens)
