@echo off
rem 设置脚本字符集UTF-8
chcp 65001

rem 记录开始时间
set start_time=%time%

rem 激活 Conda 环境
call activate anomalib

rem 执行 Nuitka 打包命令
rem --windows-console-mode=disable for release
python -m nuitka --mingw64 --standalone --windows-uac-admin --show-progress --show-memory^
  --include-data-files=./devices/camarea/mvcdll/*.*=./devices/camarea/mvcdll/^
  --include-data-files=./config/styles/*.*=./config/styles/^
  --include-data-files=./config/settings.yml=./config/settings.yml^
  --include-data-files=./resources/font/*.*=./resources/font/^
  --include-data-files=./resources/net/*.*=./resources/net/^
  --include-data-files=./db/database.db=./db/database.db^
  --include-module=ctypes.util,Crypto,cv2,collections,uuid,pytz,six,typing_extensions,requests,unittest.mock^
  --nofollow-import-to=torch,torchvision,numpy,ants,scipy,skimage,colormath,skimage,PIL,pandas,yaml,zipfile,matplotlib,sklearn,anomalib,open_clip,open_clip_train,lightning,lightning_fabric,openvino^
  --noinclude-unittest-mode=allow^
  --noinclude-pytest-mode=allow^
  --enable-plugin=pyside6^
  --windows-icon-from-ico=./resources/pic/logo.ico^
  --company-name='兰科智能'^
  --product-name='软管内壁缺陷检测系统'^
  --file-version=1.0.0.0^
  --product-version=1.0.0.0^
  --file-description='软管内壁缺陷检测系统'^
  --output-dir=D:\out main.py

rem 记录结束时间
set end_time=%time%

rem 计算耗时
call :CalculateTime %start_time% %end_time%
pause
exit /b

:CalculateTime
setlocal
set start=%1
set end=%2

rem 将时间格式化为 HH:MM:SS
for /f "tokens=1-3 delims=:" %%a in ("%start%") do (
    set /a start_seconds=3600*%%a + 60*%%b + %%c
)
for /f "tokens=1-3 delims=:" %%a in ("%end%") do (
    set /a end_seconds=3600*%%a + 60*%%b + %%c
)

set /a duration=end_seconds-start_seconds

rem 计算小时、分钟和秒
set /a hours=duration/3600
set /a mins=(duration%%3600)/60
set /a secs=duration%%60

echo 耗时: %hours%小时 %mins%分钟 %secs%秒
endlocal
exit /b