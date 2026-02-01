"""
Audio Utilities - Robust FFmpeg/Pydub Handler
Handles cross-platform FFmpeg detection and audio conversion
"""

import os
import sys
import shutil
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Optional, Tuple
import config

class AudioConfig:
    """Centralized audio configuration with robust FFmpeg detection"""

    _ffmpeg_path: Optional[str] = None
    _ffprobe_path: Optional[str] = None
    _initialized: bool = False

    @classmethod
    def initialize(cls) -> bool:
        """Initialize FFmpeg paths with robust detection"""
        if cls._initialized:
            return cls._ffmpeg_path is not None

        cls._initialized = True

        # Check if already configured by config.py
        try:
            from pydub import AudioSegment
            if hasattr(AudioSegment, 'converter') and AudioSegment.converter:
                existing = AudioSegment.converter
                if existing and 'ffmpeg' in str(existing).lower():
                    cls._ffmpeg_path = existing
                    cls._ffprobe_path = getattr(AudioSegment, 'ffprobe', None)
                    return True
        except ImportError:
            pass

        # Search order for FFmpeg:
        # 1. Local bin directory (bundled with app)
        # 2. System PATH
        # 3. Common Windows installation paths

        search_paths = []

        # 1. Local bin directory
        local_ffmpeg = config.BIN_DIR / "ffmpeg.exe"
        local_ffprobe = config.BIN_DIR / "ffprobe.exe"

        if local_ffmpeg.exists():
            search_paths.append(str(config.BIN_DIR))

        # 2. Check system PATH
        system_ffmpeg = shutil.which("ffmpeg")
        if system_ffmpeg:
            search_paths.append(str(Path(system_ffmpeg).parent))

        # 3. Common Windows paths
        common_paths = [
            r"C:\ffmpeg\bin",
            r"C:\Program Files\ffmpeg\bin",
            r"C:\Program Files (x86)\ffmpeg\bin",
            os.path.expanduser(r"~\ffmpeg\bin"),
            os.path.expanduser(r"~\AppData\Local\ffmpeg\bin"),
        ]
        search_paths.extend(common_paths)

        # Find working FFmpeg
        for path in search_paths:
            ffmpeg_exe = Path(path) / "ffmpeg.exe"
            ffprobe_exe = Path(path) / "ffprobe.exe"

            if ffmpeg_exe.exists():
                # Verify it actually works
                if cls._verify_ffmpeg(str(ffmpeg_exe)):
                    cls._ffmpeg_path = str(ffmpeg_exe)
                    cls._ffprobe_path = str(ffprobe_exe) if ffprobe_exe.exists() else None
                    cls._configure_pydub()
                    print(f"[AudioConfig] FFmpeg found: {cls._ffmpeg_path}")
                    return True

        print("[AudioConfig] FFmpeg not found in any location")
        return False

    @classmethod
    def _verify_ffmpeg(cls, ffmpeg_path: str) -> bool:
        """Verify FFmpeg executable works"""
        try:
            result = subprocess.run(
                [ffmpeg_path, "-version"],
                capture_output=True,
                timeout=5,
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
            )
            return result.returncode == 0
        except Exception as e:
            print(f"[AudioConfig] FFmpeg verification failed: {e}")
            return False

    @classmethod
    def _configure_pydub(cls):
        """Configure pydub to use detected FFmpeg"""
        try:
            from pydub import AudioSegment

            if cls._ffmpeg_path:
                AudioSegment.converter = cls._ffmpeg_path
                AudioSegment.ffmpeg = cls._ffmpeg_path

            if cls._ffprobe_path:
                AudioSegment.ffprobe = cls._ffprobe_path

        except ImportError:
            print("[AudioConfig] pydub not installed")

    @classmethod
    def is_available(cls) -> bool:
        """Check if audio processing is available"""
        if not cls._initialized:
            cls.initialize()
        return cls._ffmpeg_path is not None

    @classmethod
    def get_ffmpeg_path(cls) -> Optional[str]:
        """Get FFmpeg executable path"""
        if not cls._initialized:
            cls.initialize()
        return cls._ffmpeg_path


class AudioConverter:
    """Safe audio conversion with proper resource management"""

    @staticmethod
    def ogg_to_wav(ogg_path: Path, wav_path: Path) -> Tuple[bool, str]:
        """
        Convert OGG to WAV with robust error handling.
        Returns (success, error_message)
        """
        if not AudioConfig.is_available():
            return False, "FFmpeg not available"

        try:
            from pydub import AudioSegment

            # Ensure source exists
            if not ogg_path.exists():
                return False, f"Source file not found: {ogg_path}"

            # Convert using pydub
            audio = AudioSegment.from_ogg(str(ogg_path))
            audio.export(str(wav_path), format="wav")

            # Verify output
            if wav_path.exists() and wav_path.stat().st_size > 0:
                return True, ""
            else:
                return False, "Output file is empty or missing"

        except Exception as e:
            return False, f"Conversion error: {str(e)}"

    @staticmethod
    def convert_with_ffmpeg_direct(input_path: Path, output_path: Path, output_format: str = "wav") -> Tuple[bool, str]:
        """
        Direct FFmpeg conversion as fallback (bypasses pydub)
        """
        ffmpeg = AudioConfig.get_ffmpeg_path()
        if not ffmpeg:
            return False, "FFmpeg not available"

        try:
            cmd = [
                ffmpeg,
                "-y",  # Overwrite output
                "-i", str(input_path),
                "-acodec", "pcm_s16le" if output_format == "wav" else "libmp3lame",
                "-ar", "16000",  # Sample rate for speech recognition
                "-ac", "1",  # Mono
                str(output_path)
            ]

            result = subprocess.run(
                cmd,
                capture_output=True,
                timeout=30,
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
            )

            if result.returncode == 0 and output_path.exists():
                return True, ""
            else:
                error = result.stderr.decode('utf-8', errors='ignore')
                return False, f"FFmpeg error: {error[:200]}"

        except subprocess.TimeoutExpired:
            return False, "Conversion timeout"
        except Exception as e:
            return False, f"FFmpeg execution error: {str(e)}"


class SafeFileCleanup:
    """Deferred file cleanup to handle Windows file locking"""

    _pending_deletions: list = []

    @classmethod
    def schedule_deletion(cls, file_path: Path, delay_seconds: float = 1.0):
        """Schedule a file for deferred deletion"""
        import threading

        def delayed_delete():
            time.sleep(delay_seconds)
            cls._try_delete(file_path, max_retries=5, retry_delay=0.5)

        thread = threading.Thread(target=delayed_delete, daemon=True)
        thread.start()

    @classmethod
    def _try_delete(cls, file_path: Path, max_retries: int = 5, retry_delay: float = 0.5):
        """Try to delete a file with retries for locked files"""
        for attempt in range(max_retries):
            try:
                if file_path.exists():
                    # Try to release any handles
                    import gc
                    gc.collect()

                    file_path.unlink()
                    return True
            except PermissionError:
                if attempt < max_retries - 1:
                    time.sleep(retry_delay)
                else:
                    # Last resort: schedule for deletion on next restart
                    cls._pending_deletions.append(str(file_path))
                    print(f"[SafeFileCleanup] Could not delete {file_path}, scheduled for later")
            except Exception as e:
                print(f"[SafeFileCleanup] Error deleting {file_path}: {e}")

        return False

    @classmethod
    def cleanup_temp_directory(cls):
        """Clean up all temp files safely"""
        try:
            for file_path in config.TEMP_DIR.iterdir():
                if file_path.is_file():
                    cls._try_delete(file_path)
        except Exception as e:
            print(f"[SafeFileCleanup] Temp cleanup error: {e}")


# Initialize on module load (if not already done by config.py)
if not AudioConfig._initialized:
    AudioConfig.initialize()
