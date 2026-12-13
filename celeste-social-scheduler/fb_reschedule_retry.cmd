@echo off
rem Hand the Facebook slots Meta refused to hold back to Meta, once it will
rem take them. Stops on the first page-block refusal, so re-running costs one
rem call while the block lasts. Self-limiting: the task's EndBoundary is
rem before the first of those slots is due.
set PYTHONUTF8=1
cd /d "C:\Users\keita\OneDrive\Desktop\celeste-social-scheduler-live"
"C:\Python314\python.exe" tools_fb_reschedule.py >> "state\fb_reschedule.log" 2>&1
