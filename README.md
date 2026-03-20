SonicCatalog - User Manual

Author: Leon Sun

Email: luna_angel@hotmail.com

🎵 About SonicCatalog
SonicCatalog is an automated audio file organization tool designed for music collectors and users of physical audio equipment. It scans your local music library, intelligently matches filenames with cloud databases (Spotify, KKBOX, iTunes, YouTube) to find the most accurate "release year," cleanly writes the year back into the physical audio file tags, and automatically categorizes the songs into dedicated decade folders.

✨ Core Features
☁️ Cloud Cross-Verification: Integrates APIs from four major streaming platforms and video databases to automatically compare and select the most reliable release year.

🏷️ High-Compatibility Tag Writing: For older MP3s, the system automatically clears residual dual years or garbled text and forces writing in the ID3v2.3 (UTF-16) format. This ensures flawless, readable text on traditional car audio systems (such as the Pioneer MVH-245BT) or other external playback devices.

📦 Smart Decade Organization: With a single click, automatically move scattered audio files into corresponding decade folders (e.g., 1980, 1990, 2000) based on their release year.

🛡️ Safe Format Protection: Supports a wide range of lossless and lossy formats. For structurally fragile WAV files, the system automatically skips tag writing to prevent file corruption but retains the folder categorization feature.

🌐 Multi-Language Support (i18n): Features built-in Traditional Chinese and English interfaces, with dynamic loading from the external locales folder for easy text modification and expansion.

💻 Supported Audio Formats
Full Support (Read & Tag Write): .mp3, .flac, .m4a, .wma, .ogg, .ape

Partial Support (Read & Move Only): .wav

![SonicCatalog01](https://github.com/user-attachments/assets/d1477380-4d0c-4b1d-9f15-61cfb16c30b2)

![SonicCatalog02](https://github.com/user-attachments/assets/bdcff516-8e8d-4a1b-8d2a-819e840d806d)

![SonicCatalog03](https://github.com/user-attachments/assets/8ebb3449-fb0f-4ab6-8aa0-aeb6564b9b87)


🚀 Quick Start Guide
Step 1: Initial API Setup (First-Time Use)
Navigate to the [Settings] tab.

Enter your developer API keys:

KKBOX Client ID / Secret

Spotify Client ID / Secret

YouTube API Key

Adjust the Delay (sec): The default is 1.5 seconds. If processing a large batch of files, it is recommended to maintain or increase this delay to avoid being rate-limited by API servers.

Click Save Settings to apply.

Step 2: Scan & Verify Years (Main Task)
Navigate to the [Main] tab.

Set your directory paths:

Import Folder: Select the location of the audio files you want to process.

Output Folder: Select where the analysis report (CSV) should be saved.

Log Folder (Optional): Set this if you want to keep a text record of the execution log.

Click Start to begin scanning.

Once completed, the system will generate a Catalog.csv in your output folder. You can open this file in Excel to review or manually adjust the fetched years (always remember to save it in UTF-8 format).

Step 3: Tag Writing & Physical Organization (Toolbox)
After the main task finishes, the system automatically populates the CSV and audio paths into the Toolbox. If you manually edited the CSV, you can also operate directly from this tab:

Navigate to the [Toolbox] tab.

Verify that the CSV and Target Audio Folder paths are correct.

Execute: Write Year to ID3: Click this to accurately write the years from the CSV into the audio files. The system will automatically skip and log any files that are currently playing or marked as read-only.

Execute: Organize Folders by Decade: Click this to automatically create decade folders (e.g., 1990, 2000) within your target directory and neatly sort your audio files into them.

❓ Frequently Asked Questions (FAQ)
Q1: Why didn't the interface change immediately after switching the language?

After saving your language preference, you must restart the application. The system loads the .json language files from the locales folder during startup.

Q2: What is the difference between "Cloud Cross-Verified" and "Local ID3 Only" in the scan results?

Cloud Cross-Verified: The program successfully found a matching song on cloud platforms like Spotify or KKBOX and used the cloud's release year.

Local ID3 Only: No match was found in the cloud (often due to indie music or messy filenames), but the program successfully extracted the year from the file's existing old tags.

No Match: Neither the cloud nor the local tags contained year information.

Q3: What if I accidentally save Catalog.csv with ANSI encoding?

The Toolbox has a built-in encoding protection mechanism. If it detects a non-UTF-8 file, the console will display a red error message: Error: CSV encoding issue. Simply open the file in Notepad or Excel and "Save As" UTF-8 (with BOM) to resolve the issue.

© 2026 Leon Sun. All rights reserved.
