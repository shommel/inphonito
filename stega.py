import argparse
import sys
import os
from PIL import Image
import numpy as np

class Steganography:
    '''
    Main steganography class for encoding and decoding messages in images
    '''
    
    DELIMITER = "###END###"
    
    def __init__(self):
        self.image = None
        self.image_path = None
    
    def load_image(self, image_path):
        '''
        Load an image from the given path
        '''
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image not found: {image_path}")
        
        self.image_path = image_path
        self.image = Image.open(image_path).convert('RGB')
        return self.image
    
    def text_to_binary(self, text):
        '''
        Convert text to binary string
        '''
        return ''.join(format(ord(char), '08b') for char in text)
    
    def binary_to_text(self, binary):
        '''
        Convert binary string to text
        '''
        chars = []
        for i in range(0, len(binary), 8):
            byte = binary[i:i+8]
            if len(byte) == 8:
                try:
                    chars.append(chr(int(byte, 2)))
                except ValueError:
                    break
        return ''.join(chars)
    
    def get_max_message_size(self, image):
        '''
        Calculate maximum message size for the image
        '''
        width, height = image.size
        # 3 channels (RGB), 1 bit per channel, minus space for delimiter
        max_bits = width * height * 3
        max_chars = (max_bits // 8) - len(self.DELIMITER) - 10
        return max_chars
    
    def encode(self, image_path, message, output_path=None):
        '''
        Encode a message into an image
        '''
        # Load image
        image = self.load_image(image_path)
        
        # Check message size
        max_chars = self.get_max_message_size(image)
        if len(message) > max_chars:
            raise ValueError(f"Message too long! Maximum {max_chars} characters for this image.")
        
        # Add delimiter
        message_with_delimiter = message + self.DELIMITER
        binary_message = self.text_to_binary(message_with_delimiter)
        
        # Convert image to numpy array
        img_array = np.array(image)
        flat_array = img_array.flatten()
        
        # Encode message in LSB
        for i, bit in enumerate(binary_message):
            flat_array[i] = (flat_array[i] & 0xFE) | int(bit)
        
        # Reshape back to image
        encoded_array = flat_array.reshape(img_array.shape)
        encoded_image = Image.fromarray(encoded_array.astype('uint8'))
        
        # Save image
        if output_path is None:
            base, ext = os.path.splitext(image_path)
            output_path = f"{base}_encoded.png"
        
        encoded_image.save(output_path, 'PNG')
        
        return output_path, len(message)
    
    def decode(self, image_path):
        '''
        Decode a message from an image
        '''
        # Load image
        image = self.load_image(image_path)
        
        # Convert image to numpy array
        img_array = np.array(image)
        flat_array = img_array.flatten()
        
        # Extract LSBs
        binary_message = ''
        for value in flat_array:
            binary_message += str(value & 1)
        
        # Convert binary to text and look for delimiter
        text = ''
        chunk_size = 8
        
        for i in range(0, len(binary_message) - chunk_size, chunk_size):
            byte = binary_message[i:i+chunk_size]
            try:
                char = chr(int(byte, 2))
                text += char
                
                # Check for delimiter
                if text.endswith(self.DELIMITER):
                    text = text[:-len(self.DELIMITER)]
                    return text
            except:
                # If we hit an error, try to return what we have
                if self.DELIMITER in text:
                    return text.split(self.DELIMITER)[0]
                continue
        
        # Check if we found any message
        if self.DELIMITER in text:
            return text.split(self.DELIMITER)[0]
        
        return None


def main():
    parser = argparse.ArgumentParser(
        description='Steganography Tool - Hide and extract messages in images',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  Encode a message:
    %(prog)s encode -i image.png -m "Secret message" -o output.png
    %(prog)s encode -i photo.jpg -f message.txt
    
  Decode a message:
    %(prog)s decode -i encoded_image.png
    %(prog)s decode -i encoded_image.png -o extracted.txt
    
  Get image info:
    %(prog)s info -i image.png
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Command to execute')
    
    # Encode subcommand
    encode_parser = subparsers.add_parser('encode', help='Hide a message in an image')
    encode_parser.add_argument('-i', '--input', required=True, help='Input image path')
    encode_group = encode_parser.add_mutually_exclusive_group(required=True)
    encode_group.add_argument('-m', '--message', help='Message to hide')
    encode_group.add_argument('-f', '--file', help='Text file containing message to hide')
    encode_parser.add_argument('-o', '--output', help='Output image path (default: input_encoded.png)')
    
    # Decode subcommand
    decode_parser = subparsers.add_parser('decode', help='Extract a message from an image')
    decode_parser.add_argument('-i', '--input', required=True, help='Input image path')
    decode_parser.add_argument('-o', '--output', help='Output text file (optional)')
    
    # Info subcommand
    info_parser = subparsers.add_parser('info', help='Get information about an image')
    info_parser.add_argument('-i', '--input', required=True, help='Input image path')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    stego = Steganography()
    
    try:
        if args.command == 'encode':
            # Get message
            if args.message:
                message = args.message
            else:
                with open(args.file, 'r', encoding='utf-8') as f:
                    message = f.read()
            
            # Encode
            print(f"📝 Encoding message into {args.input}...")
            output_path, msg_len = stego.encode(args.input, message, args.output)
            print(f"✅ Success! Message ({msg_len} characters) hidden in: {output_path}")
            
        elif args.command == 'decode':
            print(f"🔍 Extracting message from {args.input}...")
            message = stego.decode(args.input)
            
            if message:
                print(f"✅ Message found ({len(message)} characters):")
                print("-" * 50)
                
                if args.output:
                    with open(args.output, 'w', encoding='utf-8') as f:
                        f.write(message)
                    print(f"Message saved to: {args.output}")
                else:
                    print(message)
                
                print("-" * 50)
            else:
                print("❌ No hidden message found in this image.")
        
        elif args.command == 'info':
            image = stego.load_image(args.input)
            width, height = image.size
            max_chars = stego.get_max_message_size(image)
            
            print(f"📊 Image Information:")
            print(f"  File: {args.input}")
            print(f"  Dimensions: {width} x {height} pixels")
            print(f"  Mode: {image.mode}")
            print(f"  Format: {image.format if image.format else 'Unknown'}")
            print(f"  Max message capacity: {max_chars:,} characters")
            
            # Try to detect if there's a message
            print(f"\n🔍 Checking for hidden message...")
            message = stego.decode(args.input)
            if message:
                print(f"  ✅ Hidden message detected ({len(message)} characters)")
            else:
                print(f"  ❌ No hidden message found")
    
    except FileNotFoundError as e:
        print(f"❌ Error: {e}")
        sys.exit(1)
    except ValueError as e:
        print(f"❌ Error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
