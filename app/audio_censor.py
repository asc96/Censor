import warnings
from math import ceil, isfinite
from pathlib import Path
from typing import NotRequired, TypedDict

import whisperx
from better_profanity import profanity
from pydub import AudioSegment
from pydub.generators import Sine
from rich import print_json

warnings.filterwarnings("ignore")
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

    def censor_audio(
        self,
        audio_file_path: str,
        word_segments: list[Word],
        output_path: str,
        beep: bool = True,
    ) -> None:
        """Replace flagged intervals with silence or a beep, then export."""

        audio = AudioSegment.from_file(audio_file_path)
        frame_rate = audio.frame_rate
        frame_count = int(audio.frame_count())
        beep_audio = None

        if beep:
            tone = Sine(1000, sample_rate=frame_rate, bit_depth=audio.sample_width * 8)
            beep_audio = tone.to_audio_segment(volume=-12).set_channels(audio.channels)

        for segment in word_segments:
            if not segment.get("flagged"):
                continue

            start, end = segment.get("start"), segment.get("end")

            if start is None or end is None or not 0 <= start < end or not isfinite(end):
                raise ValueError(f"Invalid timestamps for flagged word {segment['word']!r}")

            start_frame = int(min(start * frame_rate, frame_count))
            end_frame = ceil(min(end * frame_rate, frame_count))

            if end_frame <= start_frame:
                raise ValueError(f"Flagged word {segment['word']!r} starts outside the audio")

            if beep_audio is None:
                replacement = audio.get_sample_slice(start_frame, end_frame).apply_gain(float("-inf"))
            else:
                # Keep tone phase consistent where flagged intervals overlap.
                tone_start = start_frame % frame_rate
                tone_end = tone_start + end_frame - start_frame
                replacement = (beep_audio * ceil(tone_end / frame_rate)).get_sample_slice(
                    tone_start, tone_end
                )

            audio = audio.get_sample_slice(0, start_frame) + replacement + audio.get_sample_slice(end_frame)

        output_format = Path(output_path).suffix.lstrip(".").lower() or "wav"
        audio.export(output_path, format=output_format).close()

### TESTING ###
# ac = AudioCensor()
# raw_words = ac.transcribe_audio("app/resources/sample.wav")
# words = ac.detect_profanity(raw_words)

# ac.censor_audio(
#     audio_file_path="app/resources/sample.wav",
#     output_path="app/resources/sample-censored.wav",
#     word_segments=words,
# )

# print_json(data=words)

'''
def mute_audio(
        self,
        input_path: str,
        output_path: str,
        word_segments: list[Word],
        beep: bool = True,
    ) -> None:
        audio = AudioSegment.from_file(input_path)

        for segment in word_segments:
            if not segment.get("flagged", False):
                continue

            start_ms = max(0, int(segment["start"] * 1000))
            end_ms = min(len(audio), int(segment["end"] * 1000))

            if end_ms <= start_ms:
                continue

            replacement = AudioSegment.silent(duration=end_ms - start_ms)

            if beep:
                replacement = (
                    Sine(1000)
                    .to_audio_segment(duration=end_ms - start_ms)
                    .apply_gain(-6)
                )

            audio = audio[:start_ms] + replacement + audio[end_ms:]

        output_format = Path(output_path).suffix.lstrip(".").lower() or "wav"
        audio.export(output_path, format=output_format)
'''
