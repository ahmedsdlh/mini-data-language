"""
Command-line interface for the Mini Data Language.
"""

import argparse
import sys
from pathlib import Path

from .interpreter import DataLanguageInterpreter
from .exceptions import DataLanguageError
from . import __version__


def create_parser() -> argparse.ArgumentParser:
    """Create the command-line argument parser."""
    parser = argparse.ArgumentParser(
        prog='mini-data-lang',
        description='A simple domain-specific language for data analysis',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  mini-data-lang script.mdl           # Execute a script file
  mini-data-lang -i                   # Start interactive mode
  mini-data-lang --debug script.mdl   # Execute with debug output
        """
    )
    
    parser.add_argument(
        'script',
        nargs='?',
        help='Script file to execute (.mdl file)'
    )
    
    parser.add_argument(
        '-i', '--interactive',
        action='store_true',
        help='Start interactive mode'
    )
    
    parser.add_argument(
        '--debug',
        action='store_true',
        help='Enable debug output'
    )
    
    parser.add_argument(
        '--version',
        action='version',
        version=f'Mini Data Language {__version__}'
    )
    
    parser.add_argument(
        '--reset',
        action='store_true',
        help='Reset interpreter state before execution'
    )
    
    parser.add_argument(
        '--info',
        action='store_true',
        help='Show interpreter context information after execution'
    )
    
    return parser


def main():
    """Main entry point for the CLI."""
    parser = create_parser()
    args = parser.parse_args()
    
    # Create interpreter
    interpreter = DataLanguageInterpreter(debug=args.debug)
    
    try:
        # Reset if requested
        if args.reset:
            interpreter.reset()
        
        # Execute script or start interactive mode
        if args.script:
            script_path = Path(args.script)
            
            if not script_path.exists():
                print(f"Error: Script file '{args.script}' not found", file=sys.stderr)
                sys.exit(1)
            
            print(f"Executing script: {args.script}")
            print("-" * 50)
            
            interpreter.execute_script(args.script)
            
            print("-" * 50)
            print("Script execution completed")
            
        elif args.interactive:
            interpreter.interactive_mode()
            
        else:
            print("Error: Please specify a script file or use -i for interactive mode", file=sys.stderr)
            parser.print_help()
            sys.exit(1)
        
        # Show context info if requested
        if args.info:
            print("\n" + "=" * 50)
            print("Interpreter Context Information:")
            print("=" * 50)
            
            info = interpreter.get_context_info()
            for key, value in info.items():
                print(f"{key}: {value}")
    
    except DataLanguageError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    
    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    
    except KeyboardInterrupt:
        print("\nInterrupted by user", file=sys.stderr)
        sys.exit(1)
    
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        if args.debug:
            raise
        sys.exit(1)


if __name__ == '__main__':
    main()
