#!/bin/bash
# Test script for gui_phone_agent skill

echo "=== Testing GUI Phone Agent ==="
echo "Device status:"
adb devices

echo -e "\n=== Testing simple task ==="
echo '{"message": "/gui 打开相册"}' | python /Users/yuxiang/workspaces/my_openclaw/.openclaw/workspace/skills/gui_phone_agent/scripts/execute_gui_task.py 2>&1 | head -50
