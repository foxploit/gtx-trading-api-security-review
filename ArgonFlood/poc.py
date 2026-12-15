# === IMPORTS === #

import os
import requests
from pwn import log
from dotenv import load_dotenv

# === VARIABLES === #

SECRETS = load_dotenv()
ADMIN_MAIL = os.getenv("ADMIN_MAIL")
ADMIN_PASS = os.getenv("ADMIN_PASS")

# === FUNCTIONS === #

def admin_login():
  pass

def create_test_user():
  create_process = log.progress("Creating Auditor role test user")


