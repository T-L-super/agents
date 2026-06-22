@echo off
chcp 65001 >nul
title 申学邦 RAG 服务 - 端口 8180
echo ========================================
echo   申学邦 RAG 问答系统
echo   地址: http://localhost:8180
echo   内网: http://10.9.8.137:8180
echo ========================================
echo.

:loop
echo [%date% %time%] 启动服务...
python -m uvicorn app.main:app --host 0.0.0.0 --port 8180
echo [%date% %time%] 服务异常退出，5秒后自动重启...
timeout /t 5 /nobreak >nul
goto loop
