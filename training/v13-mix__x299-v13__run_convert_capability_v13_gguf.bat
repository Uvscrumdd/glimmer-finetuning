@echo off
set PYTHONUTF8=1
set TORCHDYNAMO_DISABLE=1
set TORCHINDUCTOR_DISABLE=1
set PYTHONUNBUFFERED=1
E:\glimmer-mvp\venv\Scripts\python.exe E:\glimmer-mvp\convert_capability_v13_gguf.py > E:\glimmer-mvp\convert_capability_v13_gguf.log 2>&1
