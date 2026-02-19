#!/bin/zsh
# Wrapper to start OpenClaw Gateway with user environment
source ~/.zshrc
exec openclaw-gateway "$@"
