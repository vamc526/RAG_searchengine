"""Audio file processor"""
from pathlib import Path
from typing import List, Dict, Any
import librosa
import speech_recognition as sr

from .base import BaseProcessor


class AudioProcessor(BaseProcessor):
    """Processor for audio files"""
    
    def __init__(self):
        super().__init__()
        self.supported_extensions = ['.mp3', '.wav', '.flac', '.ogg', '.m4a', '.aac']
    
    def can_process(self, file_path: Path) -> bool:
        """Check if file is an audio file"""
        return file_path.suffix.lower() in self.supported_extensions
    
    def process(self, file_path: Path, metadata: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Process audio file and extract transcription"""
        chunks = []
        base_metadata = self.extract_metadata(file_path)
        if metadata:
            base_metadata.update(metadata)
        
        try:
            # Extract audio metadata
            y, sr_rate = librosa.load(str(file_path), sr=None)
            duration = librosa.get_duration(y=y, sr=sr_rate)
            
            audio_metadata = {
                **base_metadata,
                "duration_seconds": float(duration),
                "sample_rate": int(sr_rate),
                "chunk_type": "audio"
            }
            
            # Try to transcribe audio
            try:
                recognizer = sr.Recognizer()
                with sr.AudioFile(str(file_path)) as source:
                    audio = recognizer.record(source)
                    transcription = recognizer.recognize_google(audio)
                
                chunks.append(self._create_chunk(
                    content=transcription,
                    metadata=audio_metadata,
                    content_type="audio"
                ))
            except Exception as transcribe_error:
                # If transcription fails, create metadata chunk
                chunks.append(self._create_chunk(
                    content=f"Audio file: {file_path.name} (Duration: {duration:.2f}s, Sample Rate: {sr_rate}Hz)",
                    metadata=audio_metadata,
                    content_type="audio"
                ))
        
        except Exception as e:
            raise Exception(f"Failed to process audio: {str(e)}")
        
        return chunks
