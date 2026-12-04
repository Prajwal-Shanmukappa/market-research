# env_config.py — IBM watsonx.ai environment configuration
# This file holds defaults; override with real .env or OS environment variables

import os
from dotenv import load_dotenv

load_dotenv()

WATSONX_API_KEY    = os.getenv("WATSONX_API_KEY",    "lYer_GOWwKdDMmeEUbO6CUfc_G7U7k7hY0_nGaCURFwg")
WATSONX_PROJECT_ID = os.getenv("WATSONX_PROJECT_ID", "b731dbce-c267-49c6-8f3f-7f41de2a4c5e")
WATSONX_URL        = os.getenv("WATSONX_URL",        "https://us-south.ml.cloud.ibm.com")
WATSONX_MODEL      = os.getenv("WATSONX_MODEL",      "ibm/granite-3-3-8b-instruct")
PORT               = int(os.getenv("PORT",           "5000"))
