# InPHOnito - Steganography CLI Tool

A powerful command-line tool for hiding and extracting secret messages in images using LSB (Least Significant Bit) steganography.

## Features

- **Hide Messages** - Embed secret text into images without visible changes
- **Extract Messages** - Decode hidden messages from images
- **File Support** - Hide contents of text files or save extracted messages
- **Image Analysis** - Check image capacity and detect hidden messages
- **Multiple Formats** - Support for PNG, JPG, JPEG, BMP, and GIF images
- **Secure** - Messages are terminated with a delimiter for accurate extraction

## Requirements

- Python 3.6+
- Pillow (PIL)
- NumPy

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

Or install manually:
```bash
pip install pillow numpy
```

2. Make the script executable (optional):
```bash
chmod +x stega.py
```

## Usage

### Basic Commands

#### Hide a Message
```bash
python stega.py encode -i input.jpg -m "Your secret message here"
```

#### Extract a Message
```bash
python stega.py decode -i encoded_image.png
```

#### Get Image Information
```bash
python stega.py info -i image.png
```

### Advanced Usage

#### Hide Content from a File
```bash
python stega.py encode -i photo.jpg -f secret_document.txt -o secret_photo.png
```

#### Extract Message to a File
```bash
python stega.py decode -i secret_photo.png -o extracted_message.txt
```

#### Check Image Capacity
```bash
python stega.py info -i image.jpg
```

### Command Reference

#### `encode` - Hide a message
- `-i, --input` : Input image path (required)
- `-m, --message` : Message to hide (or use -f)
- `-f, --file` : Text file containing message to hide
- `-o, --output` : Output image path (default: input_encoded.png)

#### `decode` - Extract a message
- `-i, --input` : Input image path (required)
- `-o, --output` : Output text file (optional)

#### `info` - Get image information
- `-i, --input` : Input image path (required)

## How It Works

The tool uses **LSB (Least Significant Bit) steganography**:

1. **Encoding Process:**
   - Converts your message to binary
   - Modifies the least significant bit of each color value (RGB)
   - Adds a delimiter (`###END###`) to mark the message end
   - Saves the modified image as PNG to preserve exact pixel values

2. **Decoding Process:**
   - Reads the LSBs from the image pixels
   - Converts binary back to text
   - Stops when the delimiter is found

3. **Capacity:**
   - Each pixel has 3 color channels (RGB)
   - Each channel contributes 1 bit
   - A 1920x1080 image can hold ~750,000 characters

## Examples

### Example 1: Simple Message Hiding
```bash
# Hide a message
python stega.py encode -i vacation.jpg -m "Meeting at midnight"

# Later, extract it
python stega.py decode -i vacation_encoded.png
```

### Example 2: Hide Sensitive Document
```bash
# Hide document contents
python stega.py encode -i family_photo.png -f passwords.txt

# Extract to file
python stega.py decode -i family_photo_encoded.png -o recovered.txt
```

### Example 3: Check Before Encoding
```bash
# Check capacity first
python stega.py info -i small_image.jpg

# If capacity is sufficient, encode
python stega.py encode -i small_image.jpg -m "Short message"
```

## Supported Image Formats

- **Input:** PNG, JPG, JPEG, BMP, GIF
- **Output:** PNG (to preserve exact pixel values)

## Important Notes

- Always save encoded images as PNG to maintain data integrity
- JPEG compression will destroy hidden messages
- Larger images can store more data
- The visual changes are imperceptible to the human eye
- Keep backups of original images

## Security Considerations

This tool provides basic steganography for learning and privacy purposes:
- Messages are not encrypted (consider encrypting before hiding)
- The method is well-known and detectable by steganalysis tools
- For serious security needs, combine with encryption

## Troubleshooting

**Message too long error:**
- Use a larger image or shorter message
- Check capacity with `info` command

**No message found:**
- Ensure the image contains a hidden message
- Image may have been compressed or edited

**Corrupted output:**
- Ensure output is saved as PNG
- Avoid editing the encoded image

---

**Disclaimer:** This tool is for educational purposes. I made this under two hours during a self imposed code jam. Users are responsible for complying with applicable laws and regulations.