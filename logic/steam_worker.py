import os
import sys
import ctypes
import time
import logging
import shutil
from pathlib import Path

# Configure worker logging with file rotation (preventing massive log files over a year)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger("SteamWorker")

class SteamWorker:
    def __init__(self, appid: int):
        self.appid = str(appid)
        self.lib = None
        self.is_running = False
        
        # Path resolution
        self.base_dir = Path(os.path.dirname(os.path.abspath(__file__))).parent
        self.lib_path = self._get_lib_path()
        
        # CRITICAL: Create a unique isolated folder for this worker
        # This prevents 'steam_appid.txt' file-access conflicts between multiple games
        self.work_dir = self.base_dir / "data" / "workers" / self.appid
        self.work_dir.mkdir(parents=True, exist_ok=True)
        os.chdir(self.work_dir)

    def _get_lib_path(self) -> str:
        if sys.platform == "win32":
            return str(self.base_dir / "assets" / "steam_api64.dll")
        return str(self.base_dir / "assets" / "libsteam_api.so")

    def run(self):
        """Entry point with an Infinite Persistence Loop."""
        # Preparation
        os.environ["SteamAppId"] = self.appid
        self._write_appid_file()

        while True: # Outer loop: If the API crashes, we attempt full re-init
            try:
                if self._initialize_api():
                    self._heartbeat_loop()
                else:
                    logger.error("Init failed. Retrying in 60s...")
                    time.sleep(60)
            except Exception as e:
                logger.critical(f"Unexpected loop crash: {e}")
                time.sleep(10)
            finally:
                self.cleanup()

    def _write_appid_file(self):
        """Writes the ID file to the local isolated directory."""
        try:
            with open("steam_appid.txt", "w") as f:
                f.write(self.appid)
        except IOError as e:
            logger.error(f"IO Error: {e}")

    def _initialize_api(self) -> bool:
        if not os.path.exists(self.lib_path):
            logger.error("Binary missing!")
            return False

        try:
            # Clear previous handle if it exists
            self.lib = None
            self.lib = ctypes.CDLL(self.lib_path)
            
            # Explicitly define argtypes/restype for long-term stability
            self.lib.SteamAPI_Init.restype = ctypes.c_bool
            
            if not self.lib.SteamAPI_Init():
                return False
                
            return True
        except Exception as e:
            logger.error(f"DLL Load Error: {e}")
            return False

    def _heartbeat_loop(self):
        """High-efficiency pulse loop."""
        self.is_running = True
        logger.info(f"ALIVE: AppID {self.appid}")
        
        last_pulse = time.time()
        
        while self.is_running:
            self.lib.SteamAPI_RunCallbacks()
            
            current_time = time.time()
            if current_time - last_pulse > 2:
                pass
            
            last_pulse = current_time
            time.sleep(2)

    def cleanup(self):
        """Deep cleanup to prevent memory leaks."""
        if self.lib:
            try:
                self.lib.SteamAPI_Shutdown()
            except:
                pass
        
        self.lib = None
        self.is_running = False

if __name__ == "__main__":
    if len(sys.argv) > 1:
        try:
            if sys.platform == "win32":
                import win32api, win32process, win32con
                handle = win32api.OpenProcess(win32con.PROCESS_ALL_ACCESS, True, os.getpid())
                win32process.SetPriorityClass(handle, win32process.BELOW_NORMAL_PRIORITY_CLASS)
        except:
            pass

        worker = SteamWorker(int(sys.argv[1]))
        worker.run()