
## **Digitalframe**

Simple digital frame application developed in Python using [raylib](https://electronstudio.github.io/raylib-python-cffi/README.html#quickstart). This project is designed to run on homemade digitalframe built around a **Raspberry Pi4** and 4k monitor. The [www.thedigitalpictureframe.com](https://www.thedigitalpictureframe.com/category/build-your-own/) is a good starting point if you want to build your digitalframe. The application runs on both **Windows** and **Linux** (naturally, aside from Raspberry-specific details), which opens up the possibility of using hardware other than the Raspberry. The application can be controlled with a simple wireless keyboard, a Bluetooth remote control, home automation systems such as 'Home Assistant' or [voice assistants](voice.md) . The focus is on the photographic component, while the video, 3D, and real-time procedural art algorithms (fractals, strange attractors, and generative paintings) are my attempt to delve deeper into the 2D/3D rendering features of the raylib library.

## **🚀 Key Features**

* **Multi-format Support:** Native rendering of images (JPG, HEIC, HEIF, TIF), videos (MP4, AVI, MOV, WAV) with the support of OpenCV and ffmpeg, and 3D models (GLB, OBJ) and real-time procedural art algorithms (.ALGO).  
* **Visual Enhancements:**
  * Automatic "matte" background and borders depending on image size
  * Matte texture and borders customizable
  * Pairing of vertical images
  * Filter by folder, metadata and visual content (CLIP Engine)
* **Direct hardware integration (Raspberry only):**
  * **PIR Sensor:** For automatic screen power management based on human presence.
  * **BH1750 Light Sensor:** For automatic set image brightness to the room lux.
* **Remote Control Support:**
  * Provides an automatic integration into [Home Assistant](https://www.home-assistant.io/) via MQTT discovery.
  * Dynamic key mapping for external HID devices like the BoxPut Remote or Bluedot.  
  * [Voice Control](voice.md)
  
  * Light and Motion sensor via MQTT for Automatic screen power management based on human presence and ambient light photo blend.
You can integrate external sensors (such as PIR motion detectors or BH1750 ambient light sensors) via MQTT to dynamically control motion tracking and display brightness. For an example of an external sensor node exporting motion, lux, and camera streams via MQTT, check out the [RVML Project](https://github.com/johndeckardsoftware/rvml).

* **Live Folder Monitoring:** Real-time media files update using watchdog.

## **📂 Project Structure**

| File | Description |
| :---- | :---- |
| df.py | Core engine and main application loop. |
| dfitems.py | Media indexing and scanning logic. |
| dfimage.py | Image handler. |
| dfvideo.py | Video handler. |
| dfmodel.py | 3D model in .GLB format handler.|
| dfalgorithm.py | Procedural and generative algorithm item handler.|
| algorithms.py | Collection of fractal, chaotic attractor, and generative art algorithms.|
| dfshader.py | Shader code wrapper to easily manage shader |
| menu.py | On Screen Menu. |
| osk.py | On Screen Keyboard. |
| mqtt.py | Integration with Home Assitant. |
| csync.py | Rclone cloud folder synchronization runner. |
| indexer.py | Background CLIP feature extraction and image search indexer. |
| voice.py | Local & cloud voice assistant handler (Fauxmo, Alexa STT, Vosk UDP, Piper TTS). |
| devices.py | Keyboard and Remote device handler. |
| plugin_manger.py | Plugin Manager. |
| plugin.py | Plugin Interface class. Define keyboard, update and draw method to interact with raylib main loop. |
| rpi_bluedot.py | Use Library and App [Bluedot](https://bluedot.readthedocs.io/en/latest/) as a Remote device. |
| rpi_pir.py | Manage PIR Sensor directly connected to Raspberry. |
| rpi_bh1750.py | Manage BH1750 Light Sensor directly connected to Raspberry. |
| config.py | Centralized JSON configuration manager. |


## **🛠️ Requirements**

### **Software**

* Python 3.10+  
* Dependencies: raylib, watchdog, psutil, paho-mqtt, exifread, bluedot, evdev, opencv-python, pygltflib, schedule, ffmpeg-python (require ffmpeg install), pillow, pillow_heif, monitorcontrol

## **🔧 Installation & Setup**

1. **Clone the repository:**  
   ```Bash  
   git clone https://github.com/johndeckardsoftware/digitalframe.git  
   cd digitalframe
   ```
2. **Create virtual env (if requested by the system):**  
   ```Bash  
   python -m venv venv/
   source venv/bin/activate
   ```
3. **Install requirements:**  
   ```Bash  
   pip install -r requirements.txt
   ```
4. **Run the application:**
   ```bash
   python ./src/df.py
   ```
   or for fullscreen
   ```
   python ./src/df.py --fullscreen
   ```

5. **First Run:**  
   * On the initial launch, if configuration file is not found, the program will prompt you to enter the path for your media folder and will create a default configuration file.
   * Key ESC to exit and Key F1 for others shortcuts

## **⚙️ Media file updates**

The FolderWatch module will detect new files and add them to the slideshow instantly. Media files can be updated remotely through the following methods:

* **Network Share (Samba):** Share your local media folder over SMB to easily drop new photos/videos from Windows, macOS, or mobile apps like Cx File Explorer. See [samba.md](https://www.google.com/search?q=samba.md) for setup instructions.
* **Cloud Sync (Rclone):** Automatically synchronize media folders from cloud providers like Google Drive, OneDrive, or Dropbox on a scheduled basis. See [cloud.md](cloud.md) for configuration details.
* **SyncThing**. See [SyncThing](https://docs.syncthing.net/)

## **🤝 Contributing & Bug Reports**

Contributions, bug reports, and feature requests are always welcome! Whether it is a small typo fix, a new feature, or reporting an issue, your help is appreciated. Please feel free to open an issue or submit a pull request on the GitHub repository.

## **📝 License**

This project is licensed under the MIT License. See the LICENSE file for details.  
---

## Acknowledgements

This software is inspired, or derive parts of the code from the following open source projects:

* [www.thedigitalpictureframe.com](https://www.thedigitalpictureframe.com/)
* https://github.com/helgeerbe/picframe
* https://github.com/n8henrie/fauxmo
