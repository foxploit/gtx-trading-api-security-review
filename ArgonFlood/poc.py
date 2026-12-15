# === IMPORTS === #

import os
import requests
from pwn import log
from dotenv import load_dotenv

# === VARIABLES === #

SECRETS = load_dotenv()
URL = os.getenv("IP")

# === FUNCTIONS === #
