#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Screenshot History Mover

This script identifies screenshots in the capture folder that are not from today
(based on the date prefix in the filename) and moves them to the history folder.

Author: Stephane H.
Created: 2024-12-19
Version: 1.0
"""

import os
import shutil
import sys
from datetime import datetime
import argparse
from pathlib import Path


def move_screenshots_to_history(screenshots_path, history_path, what_if=False):
	"""
	Move screenshots that are not from today to the history folder.
	
	Args:
		screenshots_path (str): Path to the screenshots folder
		history_path (str): Path to the history folder
		what_if (bool): Flag to show what would happen without moving files
	
	Returns:
		tuple: (moved_count, skipped_count)
	"""
	# Get today's date in the format used by screenshots (yyyy-MM-dd)
	today = datetime.now().strftime("%Y-%m-%d")
	print(f"Today's date: {today}")
	
	# Check if screenshots folder exists
	if not os.path.exists(screenshots_path):
		print(f"Error: Screenshots folder not found: {screenshots_path}")
		return 0, 0
	
	# Create history folder if it doesn't exist
	if not os.path.exists(history_path):
		if not what_if:
			os.makedirs(history_path, exist_ok=True)
			print(f"Created history folder: {history_path}")
		else:
			print(f"Would create history folder: {history_path}")
	
	# Get all files in the screenshots folder
	try:
		files = [f for f in os.listdir(screenshots_path) if os.path.isfile(os.path.join(screenshots_path, f))]
	except PermissionError:
		print(f"Error: Permission denied accessing folder: {screenshots_path}")
		return 0, 0
	
	if not files:
		print("No files found in screenshots folder.")
		return 0, 0
	
	moved_count = 0
	skipped_count = 0
	
	for filename in files:
		# Check if filename starts with a date pattern (yyyy-MM-dd)
		if filename.startswith(today):
			print(f"Skipped (today's file): {filename}")
			skipped_count += 1
			continue
		
		# Check if filename starts with any date pattern
		if len(filename) >= 10 and filename[4] == '-' and filename[7] == '-':
			try:
				# Try to parse the date from the beginning of the filename
				date_part = filename[:10]
				datetime.strptime(date_part, "%Y-%m-%d")
				
				# If we get here, it's a valid date that's not today
				source_path = os.path.join(screenshots_path, filename)
				destination_path = os.path.join(history_path, filename)
				
				# Check if destination file already exists
				if os.path.exists(destination_path):
					timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
					name_without_ext, extension = os.path.splitext(filename)
					new_name = f"{name_without_ext}_{timestamp}{extension}"
					destination_path = os.path.join(history_path, new_name)
				
				if what_if:
					print(f"Would move: {filename} -> {destination_path}")
				else:
					try:
						shutil.move(source_path, destination_path)
						print(f"Moved: {filename}")
						moved_count += 1
					except Exception as e:
						print(f"Error moving {filename}: {e}")
				
			except ValueError:
				# Not a valid date format
				print(f"Skipped (no valid date prefix): {filename}")
				skipped_count += 1
		else:
			print(f"Skipped (no date prefix): {filename}")
			skipped_count += 1
	
	return moved_count, skipped_count


def main():
	"""
	Main function to handle command line arguments and execute the script.
	
	Author: Stephane H.
	Date: 2024-12-19
	"""
	parser = argparse.ArgumentParser(
		description="Move screenshots that are not from today to the history folder.",
		formatter_class=argparse.RawDescriptionHelpFormatter,
		epilog="""
Examples:
  python move_screenshots_to_history.py
    Moves all screenshots not from today to the history folder.
    
  python move_screenshots_to_history.py --what-if
    Shows what would be moved without actually moving files.
    
  python move_screenshots_to_history.py --screenshots-path "C:\\MyPath\\captures" --history-path "C:\\MyPath\\historique"
    Uses custom paths for screenshots and history folders.
        """
	)
	
	parser.add_argument(
		'--screenshots-path',
		default=r"C:\\Users\\stephane.hirt.ext\\Pictures\\capture",
		help='Path to the screenshots folder (default: %(default)s)'
	)
	
	parser.add_argument(
		'--history-path',
		default=r"C:\\Users\\stephane.hirt.ext\\Pictures\\capture\\historique",
		help='Path to the history folder (default: %(default)s)'
	)
	
	parser.add_argument(
		'--what-if',
		action='store_true',
		help='Show what would happen without actually moving files'
	)
	
	args = parser.parse_args()
	
	print("=== Screenshot History Mover ===")
	print(f"Screenshots folder: {args.screenshots_path}")
	print(f"History folder: {args.history_path}")
	
	if args.what_if:
		print("Running in What-If mode (no files will be moved)")
	
	try:
		moved_count, skipped_count = move_screenshots_to_history(
			args.screenshots_path, 
			args.history_path, 
			args.what_if
		)
		
		# Summary
		if args.what_if:
			print(f"\nSummary (What-If):")
			print(f"Files that would be moved: {moved_count}")
			print(f"Files that would be skipped: {skipped_count}")
		else:
			print(f"\nSummary:")
			print(f"Files moved: {moved_count}")
			print(f"Files skipped: {skipped_count}")
		
		print("\nOperation completed successfully!")
		
	except KeyboardInterrupt:
		print("\nOperation cancelled by user.")
		sys.exit(1)
	except Exception as e:
		print(f"\nAn error occurred: {e}")
		sys.exit(1)


if __name__ == "__main__":
	main()