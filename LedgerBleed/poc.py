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

if __name__ == "__main__":
  print_banner()
