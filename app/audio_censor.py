from typing import NotRequired, TypedDict

import whisperx
from better_profanity import profanity
from rich import print_json


class Word(TypedDict):
    word: str
    start: float
    end: float
    score: float
    flagged: NotRequired[bool] # Note: This field is optional and may not be present in all instances of Word.

class AudioCensor:
    def __init__(self) -> None:
        self.device = "cpu"
        self.language = "en"
        self.compute_type = "int8"
        self.model_name = "small.en"

        # Load the WhisperX transcription and alignment models
        self.transcription_model = whisperx.load_model(
            self.model_name,
            self.device,
            compute_type=self.compute_type,
            language=self.language,
        )

        # Load the alignment model and metadata
        self.alignment_model, self.alignment_metadata = whisperx.load_align_model(
            language_code=self.language, device=self.device
        )

    # Transcribe the audio file and return segments with aligned words
    def transcribe_audio(self, audio_file_path: str) -> list[Word]:
        """Transcribe English audio and return segments with aligned words."""
        audio = whisperx.load_audio(audio_file_path)
        transcript = self.transcription_model.transcribe(audio, language=self.language)
        segments = transcript["segments"]
        if not segments:
            return []

        # Align the segments with the audio
        aligned = whisperx.align(
            segments,
            self.alignment_model,
            self.alignment_metadata,
            audio,
            self.device,
            return_char_alignments=False,
        )

        # print_json(data=aligned)
        return aligned["word_segments"]

    # Detect profanity in the transcribed words
    def detect_profanity(self, word_segments: list[Word]) -> list[Word]:
        for word_segment in word_segments:
            word_segment["flagged"] = profanity.contains_profanity(word_segment["word"])
        return word_segments

ac = AudioCensor()
words = ac.transcribe_audio("app/resources/sample.wav")

print_json(data = ac.detect_profanity(words))

