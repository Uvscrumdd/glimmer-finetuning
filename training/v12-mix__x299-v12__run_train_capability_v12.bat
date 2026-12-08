@echo off
set PYTHONUTF8=1
set TORCHDYNAMO_DISABLE=1
set TORCHINDUCTOR_DISABLE=1
set PYTHONUNBUFFERED=1
set PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
E:\glimmer-mvp\venv\Scripts\python.exe E:\glimmer-mvp\train_capability_v12_r16s2048.py > E:\glimmer-mvp\train_capability_v12_r16s2048.log 2>&1
