import json

from millie_tools.server import (
    get_revit_doors, 
    renumber_doors, 
    get_door_statistics,
    reset_mock_data
)

def interactive_test():
    print("BIM Tools Interactive Test")
    print("=========================")
    
    while True:
        print("\nOptions:")
        print("1. Show all doors")
        print("2. Show doors by level")
        print("3. Renumber doors sequentially")
        print("4. Renumber doors by level")
        print("5. Get statistics")
        print("6. Reset data")
        print("7. Exit")
        
        choice = input("\nEnter choice (1-7): ")
        
        if choice == "1":
            result = get_revit_doors()
            print(json.dumps(result, indent=2))
            
        elif choice == "2":
            level = input("Enter level (e.g., 'Level 1'): ")
            result = get_revit_doors(level=level)
            print(json.dumps(result, indent=2))
            
        elif choice == "3":
            start = int(input("Starting number: "))
            result = renumber_doors(pattern="sequential", start_number=start)
            print(json.dumps(result, indent=2))
            
        elif choice == "4":
            result = renumber_doors(pattern="by_level")
            print(json.dumps(result, indent=2))
            
        elif choice == "5":
            result = get_door_statistics()
            print(json.dumps(result, indent=2))
            
        elif choice == "6":
            result = reset_mock_data()
            print(json.dumps(result, indent=2))
            
        elif choice == "7":
            break

if __name__ == "__main__":
    interactive_test()