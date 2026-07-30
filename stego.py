from PIL import Image
import argparse

# 32-bit end marker to make sure that this exact bit sequence doesn't appear by pure chance in real, unencoded image data
END_MARKER = "00000001111111100000000111111110"

# hiding a message into an image 
def encode(image_path, message, output_path):
   bin_str = ""
   for ch in message:
      bin_char = format(ord(ch), '08b')
      # ord() converts char to Unicode integer; use string formatting to force 8 digits and strip the prefix
      bin_str += bin_char
   bin_str += END_MARKER # to mark the end of the message

   # the output image format should be .png
   if not output_path.lower().endswith(".png"):
      raise ValueError("Output file must be a .png to preserve the hidden message")

   # converting RGBA to RGB
   with Image.open(image_path).convert("RGB") as im:
      width, height = im.size
      # check if message is too long for the image
      total_bits = width * height * 3  # total bits the image can hold (1 pixel -> 3 slots)
      if len(bin_str) > total_bits:
         raise ValueError("Message is too long to fit in this image")  # ValueError is a built-in Python exception type
         # ValueError - right type but wrong/inappropriate value

      bit_index = 0
      for y in range(height):
         for x in range(width):
            r,g,b = im.getpixel((x,y))

            pixel = [r, g, b]
            # for 1 pixel we change the values of 3 bits - r, g, b
            for i in range(3):
               if bit_index < len(bin_str):
               # Clear the last bit of r (r & ~1), then set it to our message bit (| int(bit))
               # This changes r by at most 1, so the color looks visually identical
                  pixel[i] = (pixel[i] & ~1) | int(bin_str[bit_index])
                  bit_index += 1

            # save the new pixel value
            im.putpixel((x,y), tuple(pixel))
      # the message is saved onto a different image
      im.save(output_path)

# extracting the message from the image
def decode(image_path):
   with Image.open(image_path).convert("RGB") as im:
      width, height = im.size
      bin_str = ""
      char_str = ""
      found = False
      for y in range(height):
         for x in range(width):
            r,g,b = im.getpixel((x,y))

            for value in (r, g, b):
               # extracting the last bit of of each r, g and b
               bin_str += str(value & 1)
               # the bits (of message) extracted until the end-marker
               if bin_str.endswith(END_MARKER):
                  found = True
                  break
            else:
               continue
            break
         else:
            continue
         break         

      if not found:
         raise ValueError("No hidden message found — this image may not have been encoded or may have been modified/re-saved after encoding ")
      # removing the end-marker
      bin_str = bin_str[:-len(END_MARKER)]

      for i in range(0, len(bin_str), 8):
         chunk = bin_str[i:i+8]
         char = chr(int(chunk, 2))
         # int(chunk, 2) converts a binary string to a decimal number
         # chr() converts that number back into the actual character
         char_str += char
   return char_str

# running the file by taking commands from the terminal - using argparse
# create a parser object
parser = argparse.ArgumentParser(description="Hide or extract secret messages in images")  
# description - general summary of the whole tool, shown once at the top
subparsers = parser.add_subparsers(dest="command", help="choose 'encode' to 'Hide a message' or 'decode' to 'Extract a message'")  
# help - specific explanation for just that one arguments, shown per-item
# dest="command" stores the choice in args.command

# encode and decode take different number of arguments, hence different parsers required
# encode parser
encode_parser = subparsers.add_parser("encode", help="hide a message inside an image")
encode_parser.add_argument("image_path", help="path to original image")
encode_parser.add_argument("message", help="secret message to hide")
encode_parser.add_argument("output_path", help="where to save new image with hidden message")

# decode parser
decode_parser = subparsers.add_parser("decode", help="extract a hidden message inside an image")
decode_parser.add_argument("image_path", help="path to image containing hidden message")

# description added for each argument to make understanding better

# .parse_args() called once only on the main parser
args = parser.parse_args()
# args.command holds "encode" or "decode" depending on what the user typed
if args.command == "encode":
   try:
      encode(args.image_path, args.message, args.output_path)
      print()
      print("Encoded the message!")
      print()
   except ValueError as e:
      print()
      print("[Error] :", e)
      print()
elif args.command == "decode":
   try:
      message = decode(args.image_path)
      print()
      print(f"Decoded message : '{message}'")
      print()
   except ValueError as e:
      print()
      print("[Error] :", e)
      print()




# in readme - new_r = (r & ~1) | int(bit), about 1 pixel = 3 bits, argparse in detail, converting to rgb only
# in what i learnt - __name__ , the else part outside if, and abt argparse, try, except, raise error
"""
TODO
1. SETUP - DONE  
   - Install Pillow
   - Get a test image (any small PNG works)
   - Learn to open it, read a pixel, print it

2. ENCODE (hiding the message) - DONE
   - Take user's secret text
   - Convert text → binary (character by character)
   - Add an end-marker to binary (so decode knows when to stop)
   - Open the image, get all pixels
   - Loop through pixels, modify the last bit of R/G/B values 
     to match message bits, one bit per color value
   - Save as a new image file

3. DECODE (extracting the message) - DONE
   - Open the encoded image
   - Loop through pixels in the SAME order as encoding
   - Read the last bit of each R/G/B value
   - Keep collecting bits until you find the end-marker
   - Convert collected binary → back to text
   - Print the message

4. CLI WRAPPER - DONE
   - Use argparse so you can run:
     python stego.py encode image.png "secret msg" output.png
     python stego.py decode output.png

5. EDGE CASES / POLISH - DONE
   - What if message is too long for the image?
   - What if the image is not RGB (e.g., has alpha channel — RGBA)?
   - Clean error messages

"""


"""
in readme - write smthg similar
1. The tool converts every input image to RGB mode before processing, 
regardless of its original format (RGBA, grayscale, palette-based, etc.). 
This ensures consistent 3-values-per-pixel handling throughout the 
encode/decode logic, and avoids embedding data in the alpha channel, 
which controls transparency rather than color.
2. Note: the output image must be saved as PNG (or another lossless 
format). Saving as JPG will destroy the hidden message due to compression.
"""