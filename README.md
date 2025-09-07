cd millie-tools

# remove any pre-existing install
uv tool uninstall millie-tools

# update dependencies
uv sync

# convert millie-tools to a uv tool
uv tool install --editable .

# launch BIM automation MCP server
millie-mcp-server

# test door renumbering tools
uv run python3 test_bim_tools.py
```

# mcp.json config for cursor
"hh-custom-tools": {
  "command": "millie-mcp-server",
  "args": []
}

https://github.com/pyrevitlabs/pyRevit

```
millie-tools/                           (base directory)
├── __pycache__/
├── millie_tools/                       (Python package)
│   ├── __init__.py
│   └── server.py
├── millie_tools.extension/
│   ├── MillieTools.tab/
│   │   └── BIMChat.panel/
│   │       └── ChatInterface.pushbutton/
│   │           ├── script.py
│   │           └── icon.png (optional)
│   └── bundle.yam
├── interactive_test.py
├── langchain_agent.py
├── pyproject.toml
├── README.md
├── streamlit_chat.py
├── test_bim_tools.py
└── uv.lock
```

Phase 1: Local Development Testing (Mac)
1.1 Basic MCP Server
bashcd millie-tools

# Test server starts correctly
millie-tools-launch-server
# Should show MILLIE TOOLS banner and "environment: development"
1.2 MCP Tools Direct Testing
bash# Test individual tools
uv run python test_bim_tools.py

# Interactive testing
uv run python interactive_test.py
# Try: "Show doors", "Renumber from 101", "Get statistics"
1.3 Agent Integration Testing
bash# Test LangChain agent
uv run python langchain_agent.py test
# Verify natural language processing works

# Interactive agent chat
uv run python langchain_agent.py
# Try: "Renumber all doors starting from 101"
1.4 Web Interface Testing
bash# Test Streamlit interface
streamlit run streamlit_chat.py
# Open browser to localhost:8501
# Verify chat works with mock data
Expected Results Phase 1:

All responses show "environment": "development"
Mock data (6 doors, 2 levels) works correctly
Natural language commands execute properly
All interfaces connect to MCP server

Phase 2: Windows/Revit Environment Setup
2.1 Get Revit Access
bash# Option A: AWS EC2 Windows instance
# Option B: Local Windows VM
# Option C: Partner with Windows developer

# Install on Windows:
# - Revit (trial version)
# - PyRevit
# - Python 3.9+
# - Git
2.2 Transfer Code to Windows
bash# Clone your repo to Windows
git clone [your-repo] millie-tools
cd millie-tools

# Install dependencies
pip install -e .
# or: uv sync && uv tool install --editable .
2.3 Environment Detection Test
bash# Test environment detection (should still be "development")
millie-tools-launch-server
# Should work same as Mac

# Install PyRevit extension
# Copy millie_tools.extension/ to PyRevit extensions folder
Phase 3: PyRevit Integration Testing
3.1 PyRevit Extension Installation
bash# Copy extension to PyRevit folder
cp -r millie_tools.extension/ %APPDATA%/pyRevit/Extensions/

# Restart Revit
# Look for "MILLIE TOOLS" tab in ribbon
3.2 Button Integration Test
bash# In Revit:
# 1. Click "MILLIE TOOLS" tab
# 2. Click "Launch Chat" button
# 3. Should see dialog with launch options
# 4. Try "Simple Text Chat" first
# 5. Enter: "Show me all doors"
3.3 Real Revit Data Test
bash# Create simple Revit model with doors
# 1. Open new Revit project
# 2. Place 3-4 doors on different levels
# 3. Run your chat interface
# 4. Command: "Show me all doors"
# 5. Should show actual Revit doors, environment: "revit"
Phase 4: Full Integration Testing
4.1 Real Data Renumbering
bash# In Revit with doors placed:
# Command: "Renumber doors starting from 101"
# Verify: Doors in Revit actually get renumbered
# Check: Revit undo/redo works
4.2 Web Interface with Real Data
bash# From PyRevit button, choose "Launch Web Chat Interface"
# Should open Streamlit in browser
# Commands should work with real Revit data
# Verify changes appear in Revit model
4.3 Agent Integration with Real Data
bash# Test LangChain agent with real Revit
uv run python langchain_agent.py
# Commands should work with actual doors
# Verify environment shows "revit"
Phase 5: Performance & Error Testing
5.1 Large Model Testing
bash# Create Revit model with 50+ doors
# Test performance of door listing
# Test renumbering speed
# Monitor memory usage
5.2 Error Scenarios
bash# Test edge cases:
# - Empty model (no doors)
# - Doors without numbers
# - Invalid renumbering patterns
# - Network issues with MCP
# - Revit document not saved
5.3 Multi-User Testing
bash# If possible:
# - Test with multiple Revit instances
# - Test file sharing scenarios
# - Test with different Revit versions
Testing Checklist
Development Environment (Mac):

 MCP server starts correctly
 Mock data works
 All 4 tools function
 Agent parses natural language
 Streamlit interface works
 Error handling works

Windows Environment:

 Code transfers correctly
 Dependencies install
 Environment detection works
 PyRevit extension installs

Revit Integration:

 Extension appears in ribbon
 Chat button launches
 Simple chat works
 Web interface launches
 Environment switches to "revit"

Real Data Testing:

 Reads actual Revit doors
 Renumbering changes model
 Statistics reflect real data
 Undo/redo works in Revit

Production Readiness:

 Error handling robust
 Performance acceptable
 User experience smooth
 Documentation complete

Each phase builds on the previous one. You can validate everything up to Phase 2 on your Mac right now. Phases 3-5 require Windows/Revit access but should work smoothly since the core logic is already tested.
The beauty of your hybrid architecture is that most testing can happen in development mode, with minimal changes needed for production Revit integration.