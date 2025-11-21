@echo off
echo Installing Redis via Chocolatey (easier method)...

echo Installing Chocolatey if not present...
powershell -NoProfile -InputFormat None -ExecutionPolicy Bypass -Command "iex ((New-Object System.Net.WebClient).DownloadString('https://chocolatey.org/install.ps1'))"

echo Installing Redis...
choco install redis-64 -y

echo Starting Redis...
redis-server --service-install
redis-server --service-start

echo Redis setup complete!
pause