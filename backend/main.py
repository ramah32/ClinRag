# Core backend
import fastapi
import uvicorn
import sqlalchemy
import psycopg2

# Environment & config
import dotenv

# Database tools
import alembic

# HTTP client
import httpx

# AI / RAG
import qdrant_client
import sentence_transformers
import llama_index

# Data handling
import pandas

# Tokenization
import tiktoken

# Auth (optional)
import jose
import passlib

print("✅ All imports successful!")