@echo off
rem Double-click to publish the site. This file can be copied to the desktop.
wsl.exe -d Ubuntu-24.04 --cd /home/robinp/code/art-site bash -lc "./publish %*"
pause
