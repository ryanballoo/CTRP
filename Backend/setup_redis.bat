@echo off
echo Installing Redis for Windows...

echo Downloading Redis...
curl -L -o redis.zip https://github.com/microsoftarchive/redis/releases/download/win-3.0.504/Redis-x64-3.0.504.zip

echo Extracting Redis...
powershell -command "Expand-Archive -Path redis.zip -DestinationPath C:\redis -Force"

echo Adding Redis to PATH...
setx PATH "%PATH%;C:\redis" /M

echo Starting Redis server...
cd C:\redis
start redis-server.exe

echo Redis setup complete!
pause