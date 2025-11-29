This program is used to detect a specified target desktop icon. If the target is a text application like Notepad for example, it will open the application
and insert data using Notepad and then it will close. Once the application finishes its processing, we will have several txt files containing data that were extracted from a data source as JSON.
If the target application isn't a text application, it simply tracks where does its icon lie on the desktop and opens it and that's it.

This program is generic and not coupled to a certain target. The user of this program can specficy its target by passing the application target name like this:
<img width="1103" height="639" alt="2025-11-29_145318" src="https://github.com/user-attachments/assets/5eeec351-e793-41b1-b24f-fde225012c9f" />

Several technologies and tools were used in order to build this program:
- Python
- OpenCV for image processing and detecting the icon
- PyAutoGUI for automating keyboard and mouse control
- PyTesseract for reading texts under icons for additional verfication and confidence
- JSON for data representation whether it's for application config data or application data like posts data for example

Here are some screeshots which were required in the assessment:

# Top-Left Area Photo:
<img width="1920" height="1080" alt="2025-11-29_023727" src="https://github.com/user-attachments/assets/a9e1aae3-0dcb-4a66-b1ab-0fc5e1d177b3" />

# Bottom-Right Area Photo:
<img width="1920" height="1080" alt="2025-11-29_024904" src="https://github.com/user-attachments/assets/1fb497a4-26c1-462d-8502-0a64d5770f6f" />

# Center Area Photo:
<img width="1920" height="1080" alt="2025-11-29_024136" src="https://github.com/user-attachments/assets/4d241fbe-67c3-431a-b7aa-9aa4b59a7831" />


In order to run this program, the following packages must be installed first:
- cv2
- pytesseract
- pyautogui

How to run the program: Open a command prompt inside the program folder
Type: python Main.py
This will run the program and it will look for a Notepad icon by default since this is the default behaviour in case we don't supplement it with a specific application.

In case you want to run the program on a specific icon/application, go to the program folder. You will see a file called "app_config.json", this json file contains the config of the application you want to be specified. Let's take a look at its structure and how it works:
<img width="1078" height="536" alt="2025-11-29_152724" src="https://github.com/user-attachments/assets/3e908b61-b816-4b1e-821c-331d68c1841b" />

First, we define an associative array, the key of it is the application name "mongodb" or "notepad" which we pass as an argument to our application in the command console.
Secondly, we define various attributes of that application in the associative array like its template_path which specifies the icon of that application which will be used to find its position on the desktop. Thirdly, we define the "ocr_words" which are the text words that belongs to the target application icon like "MongoDB" or "Notepad"
We also, specify if that application is a text application or not. It's important to specify this as it will change the behaviour of the program and if not set correctly it will lead to unexpected behaviour from the program.
