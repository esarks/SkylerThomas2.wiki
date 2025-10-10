#!/usr/bin/env python3
"""
Generate QR code for songs page
"""

import qrcode
import os

def generate_qr_code():
    """Generate QR code for skylerthomas.com/songs"""

    # URL to encode
    url = "https://skylerthomas.com/songs"

    # Create QR code instance
    qr = qrcode.QRCode(
        version=1,  # Controls size (1 is smallest, 40 is largest)
        error_correction=qrcode.constants.ERROR_CORRECT_H,  # High error correction
        box_size=10,  # Size of each box in pixels
        border=4,  # Border size in boxes
    )

    # Add data
    qr.add_data(url)
    qr.make(fit=True)

    # Create image
    img = qr.make_image(fill_color="black", back_color="white")

    # Save to KDP folder and main folder
    base_dir = os.path.dirname(os.path.abspath(__file__))

    # Save in main folder
    qr_path_main = os.path.join(base_dir, 'songs-qr-code.png')
    img.save(qr_path_main)
    print(f"✓ Created QR code: {qr_path_main}")

    # Also save to KDP folder
    kdp_dir = os.path.join(os.path.dirname(base_dir), 'skylerthomas2', 'KDP')
    if os.path.exists(kdp_dir):
        qr_path_kdp = os.path.join(kdp_dir, 'songs-qr-code.png')
        img.save(qr_path_kdp)
        print(f"✓ Created QR code: {qr_path_kdp}")

    print(f"\nQR code generated for: {url}")
    print("Size: 290x290 pixels (suitable for print)")

if __name__ == "__main__":
    generate_qr_code()
