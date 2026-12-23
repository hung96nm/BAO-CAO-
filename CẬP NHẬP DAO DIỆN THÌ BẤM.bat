@echo off
chcp 65001 >nul
cd /d "%~dp0"

git status --porcelain > "%TEMP%\web_report_status.txt"
for %%A in ("%TEMP%\web_report_status.txt") do set "SZ=%%~zA"
del "%TEMP%\web_report_status.txt" >nul 2>&1

if "%SZ%"=="0" (
  echo Khong co thay doi nao trong web_report.
  pause
  exit /b 0
)

git add .
git commit -m "sync web_report"
if errorlevel 1 (
  echo Commit that bai.
  pause
  exit /b 1
)

git pull --rebase origin main
if errorlevel 1 (
  echo Loi khi dong bo origin/main. Kiem tra lai xung dot.
  pause
  exit /b 1
)

git push origin main
if errorlevel 1 (
  echo Push that bai. Kiem tra mang hoac dang nhap Git.
  pause
  exit /b 1
)

echo Da day thanh cong len BAO-CAO- (cho GitHub Pages build 1-3 phut).
pause
