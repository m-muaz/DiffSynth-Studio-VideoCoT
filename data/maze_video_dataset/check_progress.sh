#!/bin/bash
# Quick script to check conversion progress

echo "=== Maze Dataset Conversion Progress ==="
echo

# Check if script is running
RUNNING=$(ps aux | grep "generate_metadata.py" | grep -v grep | wc -l)
if [ "$RUNNING" -gt 0 ]; then
    echo "✓ Conversion script is RUNNING"
    ps aux | grep "generate_metadata.py" | grep -v grep | awk '{print "  PID:", $2, "CPU:", $3"%", "MEM:", $4"%", "TIME:", $10}'
else
    echo "✗ Conversion script is NOT running"
fi

echo
echo "=== Log Output (last 20 lines) ==="
tail -20 conversion.log 2>/dev/null || echo "No log file yet"

echo
echo "=== Created Files ==="
echo "Metadata files:"
ls -lh metadata*.csv 2>/dev/null | awk '{print "  "$9, $5}' || echo "  None yet"

echo
echo "Image directories:"
for dir in 3x3 5x5 7x7 9x9; do
    if [ -d "$dir" ]; then
        COUNT=$(ls "$dir" 2>/dev/null | wc -l)
        echo "  $dir/: $COUNT files"
    else
        echo "  $dir/: Not created yet"
    fi
done

echo
echo "=== Disk Usage ==="
du -sh . 2>/dev/null

echo
echo "To monitor in real-time, run: tail -f conversion.log"
