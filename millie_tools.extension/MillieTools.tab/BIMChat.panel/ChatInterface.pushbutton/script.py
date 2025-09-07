# script.py - Chat Interface for MILLIE TOOLS
"""
Launch chat interface for natural language BIM automation
"""

from pyrevit import forms, script
import sys
import os
import subprocess
import webbrowser
from pathlib import Path

def find_millie_tools_path():
    """Find the millie-tools directory"""
    # Start from this script's location and work up
    current_path = Path(__file__).parent
    
    # Look for millie-tools directory structure
    for _ in range(5):  # Search up to 5 levels
        millie_tools_path = current_path / "millie-tools"
        if millie_tools_path.exists():
            return millie_tools_path
        current_path = current_path.parent
    
    return None

def check_streamlit_running():
    """Check if Streamlit is already running"""
    try:
        import requests
        response = requests.get("http://localhost:8501", timeout=2)
        return response.status_code == 200
    except:
        return False

def launch_streamlit():
    """Launch the Streamlit chat interface"""
    millie_path = find_millie_tools_path()
    
    if not millie_path:
        forms.alert("Could not find millie-tools directory", title="Error")
        return False
    
    streamlit_path = millie_path / "streamlit_chat.py"
    
    if not streamlit_path.exists():
        forms.alert(f"Streamlit chat not found at {streamlit_path}", title="Error")
        return False
    
    try:
        # Check if already running
        if check_streamlit_running():
            forms.alert("Chat interface is already running!\nOpening in browser...", title="Info")
            webbrowser.open("http://localhost:8501")
            return True
        
        # Launch Streamlit
        cmd = [
            sys.executable, "-m", "streamlit", "run", 
            str(streamlit_path), 
            "--server.port", "8501",
            "--server.headless", "true"
        ]
        
        # Start subprocess
        subprocess.Popen(
            cmd, 
            cwd=str(millie_path),
            creationflags=subprocess.CREATE_NEW_CONSOLE if os.name == 'nt' else 0
        )
        
        # Give it a moment to start
        import time
        time.sleep(3)
        
        # Open browser
        webbrowser.open("http://localhost:8501")
        
        forms.alert(
            "Chat interface launched!\n\n"
            "Browser should open automatically.\n"
            "If not, go to: http://localhost:8501\n\n"
            "Ask questions like:\n"
            "• 'Renumber doors starting from 101'\n"
            "• 'Show me doors on Level 2'\n"
            "• 'Get door statistics'",
            title="MILLIE TOOLS Chat"
        )
        
        return True
        
    except Exception as e:
        forms.alert(f"Failed to launch chat interface:\n{str(e)}", title="Error")
        return False

def launch_simple_chat():
    """Launch a simple PyRevit-based chat interface"""
    
    # This would be a fallback if Streamlit doesn't work
    # Simple text input dialog for commands
    
    while True:
        command = forms.ask_for_string(
            prompt="Enter BIM command (or 'quit' to exit):",
            title="MILLIE TOOLS Chat",
            default=""
        )
        
        if not command or command.lower() in ['quit', 'exit', 'q']:
            break
        
        # Here you'd call your MCP tools directly
        try:
            # Import your bridge
            millie_path = find_millie_tools_path()
            if millie_path:
                sys.path.insert(0, str(millie_path))
                from millie_tools.server import _revit_bridge
                
                # Simple command parsing
                if "doors" in command.lower() and "show" in command.lower():
                    doors = _revit_bridge.get_doors_by_level()
                    message = f"Found {len(doors)} doors in the model"
                    
                elif "renumber" in command.lower():
                    # Extract number if possible
                    import re
                    numbers = re.findall(r'\d+', command)
                    start_num = int(numbers[0]) if numbers else 101
                    
                    doors = _revit_bridge.get_doors_by_level()
                    door_ids = [d["id"] for d in doors]
                    new_numbers = [str(start_num + i) for i in range(len(doors))]
                    
                    result = _revit_bridge.renumber_doors(door_ids, new_numbers)
                    message = f"Renumbered {len(result)} doors starting from {start_num}"
                    
                else:
                    message = "Try commands like:\n• 'Show me all doors'\n• 'Renumber doors from 101'"
                
                forms.alert(message, title="Result")
            else:
                forms.alert("Could not find millie-tools path", title="Error")
                
        except Exception as e:
            forms.alert(f"Error: {str(e)}", title="Error")

def main():
    """Main function"""
    
    # Show options
    options = [
        "Launch Web Chat Interface (Recommended)",
        "Simple Text Chat",
        "Cancel"
    ]
    
    choice = forms.SelectFromList.show(
        options,
        title="MILLIE TOOLS - BIM Chat",
        button_name="Launch"
    )
    
    if choice == options[0]:
        # Try to launch Streamlit
        if not launch_streamlit():
            # Fallback to simple chat
            if forms.alert(
                "Web interface failed to launch.\nTry simple text chat instead?",
                title="Fallback Option",
                ok=True,
                cancel=True
            ):
                launch_simple_chat()
    
    elif choice == options[1]:
        launch_simple_chat()
    
    # If Cancel or no choice, do nothing

if __name__ == "__main__":
    main()