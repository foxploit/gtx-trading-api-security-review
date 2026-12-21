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
\033[33m ╚══▀▀═╝    ╚═╝      ╚═╝   \033[31m╚══════╝╚══════╝╚═╝  ╚═╝╚═╝  ╚═╝\033[0m


                                      \033[95mdesigned by foxploit\033[0m
  """)
  pass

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
