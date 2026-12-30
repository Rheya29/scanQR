import cv2


def decode_qr(image_path):
    """
    Decodes a QR code from an image.

    Parameters:
        image_path (str): Path to uploaded QR image.

    Returns:
        str | None:
            Returns the decoded URL/text if found,
            otherwise returns None.
    """

    detector = cv2.QRCodeDetector()

    image = cv2.imread(image_path)

    if image is None:
        return None

    data, points, _ = detector.detectAndDecode(image)

    if points is not None and data:
        return data.strip()

    return None