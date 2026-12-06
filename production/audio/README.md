# Arabic voice

The Python adapter uses Piper TTS, but Piper and an Arabic ONNX voice model are separate
requirements. Prepare a CSV with columns line_id,text and run:
python -m revox_studio.audio --script dialogue.csv --model models/arabic.onnx

Keep the model configuration beside the ONNX file if required by the voice package. Review
Arabic pronunciation and license. Do not commit large model files.
