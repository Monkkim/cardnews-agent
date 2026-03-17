@echo off
cd /d "d:\Antigravity File\26-3\260302 research Agent"
echo [%date% %time%] 토큰 갱신 시작 >> threads_token_refresh.log
python threads_token_manager.py --refresh >> threads_token_refresh.log 2>&1
echo [%date% %time%] 토큰 갱신 완료 >> threads_token_refresh.log
echo. >> threads_token_refresh.log
