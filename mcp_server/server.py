from mcp.server.fastmcp import FastMCP
import logging
from typing import Optional, Dict, Any, List
import json
from datetime import datetime

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def print_banner():
    banner = r"""
╔══════════════════════════════════════════════════════╗
║                                                      ║
║      ███╗   ███╗██╗██╗     ██╗     ██╗███████╗       ║
║      ████╗ ████║██║██║     ██║     ██║██╔════╝       ║
║      ██╔████╔██║██║██║     ██║     ██║█████╗         ║
║      ██║╚██╔╝██║██║██║     ██║     ██║██╔══╝         ║
║      ██║ ╚═╝ ██║██║███████╗███████╗██║███████╗       ║
║      ╚═╝     ╚═╝╚═╝╚══════╝╚══════╝╚═╝╚══════╝       ║
║                                                      ║
║     ████████╗ ██████╗  ██████╗ ██╗     ███████╗      ║
║     ╚══██╔══╝██╔═══██╗██╔═══██╗██║     ██╔════╝      ║
║        ██║   ██║   ██║██║   ██║██║     ███████╗      ║
║        ██║   ██║   ██║██║   ██║██║     ╚════██║      ║
║        ██║   ╚██████╔╝╚██████╔╝███████╗███████║      ║
║        ╚═╝    ╚═════╝  ╚═════╝ ╚══════╝╚══════╝      ║
║                                                      ║
║               BIM Automation MCP Server              ║
║             Natural Language → Revit Tasks           ║
║                                                      ║
╚══════════════════════════════════════════════════════╝
"""
    print(banner)

# Create FastMCP server
mcp = FastMCP(name="BIM Automation MCP Server")

class RevitBridge:
    """Smart bridge that adapts to environment - mock or real Revit"""
    
    def __init__(self):
        self.environment = self._detect_environment()
        self._setup_data_source()
    
    def _detect_environment(self):
        """Detect if we're running in Revit or development"""
        try:
            import clr
            clr.AddReference("RevitAPI")
            return "revit"
        except (ImportError, FileNotFoundError):
            return "development"
    
    def _setup_data_source(self):
        """Initialize data source based on environment"""
        if self.environment == "revit":
            self._setup_real_revit()
        else:
            self._setup_mock_data()
    
    def _setup_real_revit(self):
        """Initialize real Revit API connection"""
        try:
            from pyrevit import revit, DB
            self.doc = revit.doc
            self.DB = DB
            logger.info("Connected to real Revit API")
        except ImportError:
            logger.warning("PyRevit not available, falling back to mock data")
            self.environment = "development"
            self._setup_mock_data()
    
    def _setup_mock_data(self):
        """Initialize mock data for development"""
        self.doors = [
            {"id": 1, "number": "101", "level": "Level 1", "mark": "A", "room": "Office 1"},
            {"id": 2, "number": "102", "level": "Level 1", "mark": "B", "room": "Office 2"},
            {"id": 3, "number": "103", "level": "Level 1", "mark": "C", "room": "Conference"},
            {"id": 4, "number": "201", "level": "Level 2", "mark": "D", "room": "Office 3"},
            {"id": 5, "number": "202", "level": "Level 2", "mark": "E", "room": "Office 4"},
            {"id": 6, "number": "203", "level": "Level 2", "mark": "F", "room": "Break Room"},
        ]
        logger.info("Using mock Revit data for development")
    
    def get_doors_by_level(self, level: Optional[str] = None):
        """Get doors, optionally filtered by level"""
        if self.environment == "revit":
            return self._get_revit_doors(level)
        else:
            return self._get_mock_doors(level)
    
    def renumber_doors(self, door_ids: List[int], new_numbers: List[str]):
        """Renumber specific doors with new numbers"""
        if self.environment == "revit":
            return self._renumber_revit_doors(door_ids, new_numbers)
        else:
            return self._renumber_mock_doors(door_ids, new_numbers)
    
    def reset_data(self):
        """Reset data to initial state"""
        if self.environment == "development":
            self._setup_mock_data()
            return {"status": "success", "message": "Mock data reset"}
        else:
            return {"status": "error", "message": "Cannot reset real Revit data"}
    
    # Mock implementations
    def _get_mock_doors(self, level):
        """Get mock doors with optional level filter"""
        if level:
            return [door for door in self.doors if door["level"].lower() == level.lower()]
        return self.doors.copy()
    
    def _renumber_mock_doors(self, door_ids, new_numbers):
        """Renumber mock doors"""
        updated = []
        for door_id, new_number in zip(door_ids, new_numbers):
            for door in self.doors:
                if door["id"] == door_id:
                    old_number = door["number"]
                    door["number"] = new_number
                    updated.append({
                        "id": door_id,
                        "old_number": old_number,
                        "new_number": new_number,
                        "level": door["level"],
                        "room": door["room"]
                    })
                    break
        return updated
    
    # Real Revit implementations
    def _get_revit_doors(self, level):
        """Get doors from real Revit model"""
        doors = []
        try:
            door_collector = self.DB.FilteredElementCollector(self.doc)\
                               .OfCategory(self.DB.BuiltInCategory.OST_Doors)\
                               .WhereElementIsNotElementType()
            
            for door in door_collector:
                door_level = door.Level.Name if door.Level else "No Level"
                
                if level and door_level.lower() != level.lower():
                    continue
                
                doors.append({
                    "id": door.Id.IntegerValue,
                    "number": door.get_Parameter(self.DB.BuiltInParameter.DOOR_NUMBER).AsString() or "",
                    "level": door_level,
                    "mark": door.get_Parameter(self.DB.BuiltInParameter.ALL_MODEL_MARK).AsString() or "",
                    "room": self._get_door_room(door)
                })
            
        except Exception as e:
            logger.error(f"Error getting Revit doors: {e}")
            raise
        
        return doors
    
    def _renumber_revit_doors(self, door_ids, new_numbers):
        """Renumber doors in real Revit model"""
        updated = []
        
        with self.DB.Transaction(self.doc, "Renumber Doors") as trans:
            trans.Start()
            
            try:
                for door_id, new_number in zip(door_ids, new_numbers):
                    element_id = self.DB.ElementId(door_id)
                    door = self.doc.GetElement(element_id)
                    
                    if door:
                        old_number = door.get_Parameter(self.DB.BuiltInParameter.DOOR_NUMBER).AsString()
                        door.get_Parameter(self.DB.BuiltInParameter.DOOR_NUMBER).Set(new_number)
                        
                        updated.append({
                            "id": door_id,
                            "old_number": old_number,
                            "new_number": new_number,
                            "level": door.Level.Name if door.Level else "No Level",
                            "room": self._get_door_room(door)
                        })
                
                trans.Commit()
                
            except Exception as e:
                trans.RollBack()
                logger.error(f"Error renumbering Revit doors: {e}")
                raise
        
        return updated
    
    def _get_door_room(self, door):
        """Get the room associated with a door"""
        try:
            from_room = door.FromRoom
            to_room = door.ToRoom
            
            if from_room and from_room.Area > 0:
                return from_room.get_Parameter(self.DB.BuiltInParameter.ROOM_NAME).AsString()
            elif to_room and to_room.Area > 0:
                return to_room.get_Parameter(self.DB.BuiltInParameter.ROOM_NAME).AsString()
            else:
                return "No Room"
        except:
            return "Unknown"

# Global bridge instance
_revit_bridge = RevitBridge()

@mcp.tool()
def get_revit_doors(level: Optional[str] = None) -> dict:
    """
    Get all doors from the Revit model, optionally filtered by level
    
    Args:
        level: Optional level filter (e.g., "Level 1", "Level 2")
    
    Returns:
        List of doors with their properties
    """
    try:
        doors = _revit_bridge.get_doors_by_level(level)
        return {
            "status": "success",
            "environment": _revit_bridge.environment,
            "count": len(doors),
            "level_filter": level,
            "doors": doors
        }
    except Exception as e:
        return {"error": f"Failed to get doors: {str(e)}"}

@mcp.tool()
def renumber_doors(
    pattern: str = "sequential",
    start_number: int = 1,
    level: Optional[str] = None,
    prefix: str = "",
    suffix: str = ""
) -> dict:
    """
    Renumber doors in the Revit model using various patterns
    
    Args:
        pattern: Numbering pattern ("sequential", "by_level", "clockwise")
        start_number: Starting number for the sequence
        level: Optional level to filter doors (e.g., "Level 1", "Level 2")
        prefix: Optional prefix for door numbers (e.g., "D-")
        suffix: Optional suffix for door numbers (e.g., "-A")
    
    Returns:
        Results of the renumbering operation
    """
    try:
        # Get doors to renumber
        doors = _revit_bridge.get_doors_by_level(level)
        
        if not doors:
            return {"error": f"No doors found{' on ' + level if level else ''}"}
        
        # Generate new numbers based on pattern
        new_numbers = []
        
        if pattern == "sequential":
            for i in range(len(doors)):
                new_number = f"{prefix}{start_number + i}{suffix}"
                new_numbers.append(new_number)
                
        elif pattern == "by_level":
            # Group by level and number within each level
            level_groups = {}
            for door in doors:
                door_level = door["level"]
                if door_level not in level_groups:
                    level_groups[door_level] = []
                level_groups[door_level].append(door)
            
            door_to_number = {}
            for door_level, level_doors in level_groups.items():
                level_start = start_number
                if "2" in door_level:
                    level_start = 200  # Start Level 2 doors at 200
                elif "3" in door_level:
                    level_start = 300  # Start Level 3 doors at 300
                    
                for i, door in enumerate(level_doors):
                    new_number = f"{prefix}{level_start + i}{suffix}"
                    door_to_number[door["id"]] = new_number
            
            # Maintain original order for new_numbers list
            new_numbers = [door_to_number[door["id"]] for door in doors]
            
        elif pattern == "clockwise":
            # For demo purposes, assume clockwise means reverse order
            for i in range(len(doors)):
                new_number = f"{prefix}{start_number + (len(doors) - 1 - i)}{suffix}"
                new_numbers.append(new_number)
        else:
            return {"error": f"Unknown pattern: {pattern}. Use 'sequential', 'by_level', or 'clockwise'"}
        
        # Apply the renumbering
        door_ids = [door["id"] for door in doors]
        updated_doors = _revit_bridge.renumber_doors(door_ids, new_numbers)
        
        return {
            "status": "success",
            "environment": _revit_bridge.environment,
            "pattern": pattern,
            "level_filter": level,
            "doors_updated": len(updated_doors),
            "start_number": start_number,
            "prefix": prefix,
            "suffix": suffix,
            "updated_doors": updated_doors,
            "message": f"Successfully renumbered {len(updated_doors)} doors using {pattern} pattern"
        }
        
    except Exception as e:
        logger.error(f"Door renumbering failed: {str(e)}", exc_info=True)
        return {"error": f"Renumbering failed: {str(e)}"}

@mcp.tool()
def get_door_statistics() -> dict:
    """
    Get statistics about doors in the current Revit model
    
    Returns:
        Statistics about doors by level, numbering patterns, etc.
    """
    try:
        all_doors = _revit_bridge.get_doors_by_level()
        
        # Count by level
        level_counts = {}
        for door in all_doors:
            level = door["level"]
            level_counts[level] = level_counts.get(level, 0) + 1
        
        # Number ranges by level
        level_ranges = {}
        for level in level_counts:
            level_doors = [door for door in all_doors if door["level"] == level]
            numbers = [int(door["number"]) for door in level_doors if door["number"].isdigit()]
            if numbers:
                level_ranges[level] = {
                    "min": min(numbers),
                    "max": max(numbers),
                    "count": len(numbers)
                }
        
        return {
            "status": "success",
            "environment": _revit_bridge.environment,
            "total_doors": len(all_doors),
            "doors_by_level": level_counts,
            "number_ranges": level_ranges,
            "sample_doors": all_doors[:3]  # Show first 3 as examples
        }
        
    except Exception as e:
        return {"error": f"Failed to get statistics: {str(e)}"}

@mcp.tool()
def reset_mock_data() -> dict:
    """
    Reset the mock Revit data to initial state (for testing purposes)
    
    Returns:
        Confirmation of reset
    """
    try:
        result = _revit_bridge.reset_data()
        if result["status"] == "success":
            result["door_count"] = len(_revit_bridge.doors) if _revit_bridge.environment == "development" else "N/A"
        return result
    except Exception as e:
        return {"error": f"Failed to reset data: {str(e)}"}

def main():
    """Main entry point for the MCP server"""
    print_banner()
    logger.info("BIM Automation MCP Server initialized\n")

    logger.info(f"Environment detected: {_revit_bridge.environment}")
    if _revit_bridge.environment == "development":
        logger.info("Using mock Revit data for development")
    else:
        logger.info("Connected to real Revit API")
    
    logger.info("\nAvailable tools:")
    logger.info("  - get_revit_doors: List all doors in the model")
    logger.info("  - renumber_doors: Renumber doors with various patterns")
    logger.info("  - get_door_statistics: Get door statistics and ranges")
    logger.info("  - reset_mock_data: Reset to initial mock data\n")

    logger.info("Supported renumbering patterns:")
    logger.info("  - sequential: 1, 2, 3, 4...")
    logger.info("  - by_level: Level 1: 100-199, Level 2: 200-299")
    logger.info("  - clockwise: Reverse sequential order\n")

    logger.info("Example natural language commands:")
    logger.info("  - 'Renumber all doors starting from 101'")
    logger.info("  - 'Renumber doors on Level 2 with prefix D-'")
    logger.info("  - 'Renumber doors clockwise starting from 1'")
    logger.info("  - 'Show me all doors on Level 1'\n")

    logger.info("Waiting for client connections...")
    mcp.run(transport="stdio")

# Start server in stdio mode
if __name__ == "__main__":
    main()