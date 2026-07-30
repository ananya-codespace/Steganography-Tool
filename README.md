# Steganography Tool

A command-line tool built in Python that hides secret text messages inside PNG images by tweaking pixel values, and can extract them back out.

## Features
- Encode a secret message into an image, invisible to the naked eye
- Decode a message back out of an encoded image
- Automatically detects when a message is too long to fit
- Clean CLI with `encode`/`decode` subcommands via `argparse`

## Tech Stack
- Language: `Python`
- Libraries: `Pillow (PIL)`, `argparse`

## How to Run
```bash
pip install Pillow
python stego.py <command> [arguments]
```

## Usage
The tool takes two subcommands — `encode` and `decode` — each with their own required arguments, handled through `argparse`'s subparsers.

**Encode a message:**
```bash
python stego.py encode <image_path> "<message>" <output_path>
```

**Decode a message:**
```bash
python stego.py decode <image_path>
```

**Getting help:** Since `argparse` is set up with a `description` for the tool overall and a `help` string for every subcommand and argument, running any of the following prints usage info automatically:
```bash
python stego.py -h              # general help, lists 'encode' and 'decode'
python stego.py encode -h       # help specific to encode's arguments
python stego.py decode -h       # help specific to decode's arguments
```

**Important:** the output file must be saved as `.png` (or another lossless format) — the tool enforces this and raises an error otherwise. Saving as `.jpg` will destroy the hidden message, since JPEG compression alters pixel values and the message lives in the least significant bit of each pixel.  
Input images can be of any format (PNG, JPG, etc.) — they get converted to RGB internally either way.  

## How It Works

### Converting to RGB
Every input image is converted to **RGB** mode before processing, regardless of its original format (RGBA, grayscale, palette-based, etc.). This keeps the encode/decode logic consistent — always 3 color values per pixel — and avoids accidentally hiding data in the alpha channel, which controls transparency rather than color. Changing the transparency could cause weird visual side effects in some viewers/use cases.

### Encoding
- The message is converted character by character into an 8-bit binary string using `format(ord(ch), '08b')`
- A 32-bit end marker (`00000001111111100000000111111110`) is appended after the message bits, so decoding knows exactly where the hidden message stops — this specific pattern is used because it's unlikely to occur by chance (when message is not encoded into the image) in ordinary image data 
- Each pixel holds 3 usable "slots" — one bit of the message can be hidden in each of its R, G, and B values, so **1 pixel = 3 bits** of message capacity
- For each color value, the least significant bit is replaced with a message bit using `(pixel[i] & ~1) | int(bit)`:
  - `& ~1` clears the last bit of the color value to 0
  - `| int(bit)` sets that last bit to the message bit (0 or 1)
  - Since only the very last bit changes, the color shifts by at most 1 out of 255 — visually identical to the original
- The modified image is saved to a new file  
**Important:** Only standard ASCII characters are supported (letters, numbers, punctuation, spaces). Emoji and certain accented/special Unicode characters have ord() values above 255 and aren't handled correctly by the current 8-bit-per-character encoding (in this project)

### Decoding
- The image is read pixel by pixel in the same order used during encoding, extracting the last bit of each R, G, and B value
- Bits are collected until the extracted sequence ends with the same end marker used during encoding
- The collected bits are split into 8-bit chunks, each converted back to a character using `chr(int(chunk, 2))`
- If the end marker is never found, the tool assumes the image either wasn't encoded or was modified/re-saved (e.g. re-compressed) after encoding, which would have destroyed the hidden bits

## Output
- **Encode:** saves a new `.png` image with the message hidden inside, and prints a confirmation message
- **Decode:** prints the extracted message directly to the terminal
- **Errors** (message too long, wrong output format, no hidden message found) are caught and printed with an `[Error]` prefix instead of crashing
- The inputs are taken from (entered into) the terminal, and the outputs are displayed on the terminal as well

## What I Learned
- Bit manipulation with `& ~1` and `|` to modify only the least significant bit of a value without affecting the rest
- Using `argparse` with subparsers to build a CLI with multiple commands (`encode`/`decode`), each with their own required arguments and auto-generated help text
- Using `try`/`except` with a custom `raise ValueError(...)` to produce clean, specific error messages instead of letting the program crash with a generic traceback
- Using the `for...else` construct (the `else` block attached to a `for` loop, not an `if`) to break out of nested loops cleanly — the `else` only runs if the loop completes without hitting `break`, which is exactly what's needed to stop scanning pixels the moment the end marker is found

