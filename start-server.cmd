@echo off
rem Starts the Miracleborn game + lobby server and shares it on the internet with Tailscale Funnel.
rem Players open: https://plantstism.tail453247.ts.net:8443/
cd /d "%~dp0"
tailscale funnel --bg --https=8443 http://127.0.0.1:8790
echo.
echo Game link: https://plantstism.tail453247.ts.net:8443/
echo Close this window to stop the server.
echo.
node server\server.js
