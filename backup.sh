#!/bin/bash
cd /home/coraje/brainto
git add .
git commit -m "Auto-backup Brainto: $(date +'%Y-%m-%d %H:%M:%S')" || true
git push origin master || true
