@echo off
rem 12/3: let the NaverAutoSave task wake the PC from sleep so morning 예약 발행 drafts get registered (07:00-09:00 KST).
rem Double-click once. Works only when the laptop is plugged in and the company policy allows wake timers.
powershell -NoProfile -ExecutionPolicy Bypass -Command "$t = Get-ScheduledTask -TaskName NaverAutoSave; $t.Settings.WakeToRun = $true; $t.Settings.DisallowStartIfOnBatteries = $false; $t.Settings.StopIfGoingOnBatteries = $false; Set-ScheduledTask -InputObject $t | Out-Null; (Get-ScheduledTask -TaskName NaverAutoSave).Settings | Select-Object WakeToRun, DisallowStartIfOnBatteries"
powercfg /SETACVALUEINDEX SCHEME_CURRENT SUB_SLEEP RTCWAKE 1
powercfg /SETACTIVE SCHEME_CURRENT
echo.
echo Done. You can close this window.
pause
