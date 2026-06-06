#!/usr/bin/env python3
"""
AgentDeck-CLI entry point script.
"""

import sys
import os

# Add src to path
src_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "src")
if os.path.exists(src_dir):
    sys.path.insert(0, src_dir)

from agentdeck.__main__ import main

if __name__ == "__main__":
    main()
