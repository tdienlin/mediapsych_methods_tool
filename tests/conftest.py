"""Shared test setup: import the app modules from the repo root, without a running Streamlit server."""
import logging
import os
import sys
import warnings

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
logging.getLogger("streamlit").setLevel(logging.ERROR)  # "missing ScriptRunContext" noise outside `streamlit run`
warnings.filterwarnings("ignore", message=".*ScriptRunContext.*")
