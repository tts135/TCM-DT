@echo off

REM 中医诊疗系统打包后处理脚本
set DIST_DIR="dist\tcm_diagnosis_system"

echo 复制数据文件到dist目录...
xcopy /E /Y data\* %DIST_DIR%\data\
xcopy /E /Y tools\* %DIST_DIR%\tools\
xcopy /E /Y tests\* %DIST_DIR%\tests\

echo 打包完成！
echo 可执行文件位置: %DIST_DIR%\tcm_diagnosis_system.exe
echo 数据文件位置: %DIST_DIR%\data\
echo.  
echo 使用说明:
echo 1. 双击 tcm_diagnosis_system.exe 启动系统
echo 2. 数据文件位于 data 目录下，可以根据需要修改
pause