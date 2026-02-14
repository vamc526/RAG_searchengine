"""Video file processor"""
from pathlib import Path
from typing import List, Dict, Any
from moviepy.editor import VideoFileClip
import speech_recognition as sr

from .base import BaseProcessor


class VideoProcessor(BaseProcessor):
    """Processor for video files"""
    
    def __init__(self):
        super().__init__()
        self.supported_extensions = ['.mp4', '.avi', '.mov', '.mkv', '.flv', '.wmv']
    
    def can_process(self, file_path: Path) -> bool:
        """Check if file is a video file"""
        return file_path.suffix.lower() in self.supported_extensions
    
    def process(self, file_path: Path, metadata: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Process video file and extract audio transcription"""
        chunks = []
        base_metadata = self.extract_metadata(file_path)
        if metadata:
            base_metadata.update(metadata)
        
        try:
            # Extract video metadata
            video = VideoFileClip(str(file_path))
            duration = video.duration
            fps = video.fps
            size = video.size
            
            video_metadata = {
                **base_metadata,
                "duration_seconds": float(duration),
                "fps": float(fps),
                "resolution": f"{size[0]}x{size[1]}",
                "chunk_type": "video"
            }
            
            # Extract audio and transcribe
            try:
                audio = video.audio
                if audio:
                    audio_path = str(file_path).replace(file_path.suffix, '_temp_audio.wav')
                    audio.write_audiofile(audio_path, verbose=False, logger=None)
                    
                    recognizer = sr.Recognizer()
                    with sr.AudioFile(audio_path) as source:
                        audio_data = recognizer.record(source)
                        transcription = recognizer.recognize_google(audio_data)
                    
                    chunks.append(self._create_chunk(
                        content=transcription,
                        metadata=video_metadata,
                        content_type="video"
                    ))
                    
                    # Clean up temp file
                    Path(audio_path).unlink(missing_ok=True)
                else:
                    chunks.append(self._create_chunk(
                        content=f"Video file: {file_path.name} (Duration: {duration:.2f}s, Resolution: {size[0]}x{size[1]})",
                        metadata=video_metadata,
                        content_type="video"
                    ))
            
            except Exception as transcribe_error:
                # If transcription fails, create metadata chunk
                chunks.append(self._create_chunk(
                    content=f"Video file: {file_path.name} (Duration: {duration:.2f}s, Resolution: {size[0]}x{size[1]})",
                    metadata=video_metadata,
                    content_type="video"
                ))
            
            finally:
                video.close()
        
        except Exception as e:
            raise Exception(f"Failed to process video: {str(e)}")
        
        return chunks
