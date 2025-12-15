from pathlib import Path

from PIL import Image
import cv2
import numpy as np

# def _read_image(image):
#     if isinstance(image, str):
#         image = Image.open(image)
#     if isinstance(image, Image.Image):
#         image = np.array(image)
#     if not isinstance(image, np.ndarray):
#         raise TypeError(f"Unsupported type {type(image)}")
#     return image


def _read_cv2_image(image):
    if isinstance(image, str) or isinstance(image, Path):
        image = cv2.imread(str(image))
    if isinstance(image, Image.Image):
        image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
    if not isinstance(image, np.ndarray):
        raise TypeError(f"Unsupported type {type(image)}")
    return image


def _show_img(image):
    cv2.imshow("Image", image)
    cv2.waitKey(0)
    cv2.destroyAllWindows()


def _save_img(image, path):
    #cv2.imwrite("tmp_img/" + path, image)
    pass


def _make_border(cv_image, percentage=5):
    width, height = cv_image.shape[:2]
    padding = max(width, height) * percentage // 100

    cv_image = cv2.copyMakeBorder(
        cv_image,
        padding,
        padding,
        padding,
        padding,
        cv2.BORDER_CONSTANT,
        value=[255, 255, 255],
    )
    # _save_img(image, "1.cv_image.jpg")
    return cv_image


def _threshold(cv_image, threshold=230):
    gray = cv2.cvtColor(cv_image.copy(), cv2.COLOR_BGR2GRAY)
    # _save_img(gray, "1.gray.jpg")
    _, thresh = cv2.threshold(gray, threshold, 255, cv2.THRESH_BINARY_INV)
    _save_img(thresh, "2.thresh.jpg")
    return thresh


def _prepare_borders(src, percentage=2):
    width, height = src.shape[:2]
    detection = max(width, height) * percentage // 100
    kernel1 = np.ones((detection, detection), np.uint8)
    kernel2 = np.ones((detection * 2, detection * 2), np.uint8)

    out = cv2.morphologyEx(src, cv2.MORPH_DILATE, kernel1)  # расширяем белые области
    _save_img(out, "4.morphology.1.jpg")
    out = cv2.morphologyEx(out, cv2.MORPH_ERODE, kernel2)
    _save_img(out, "4.morphology.2.jpg")
    out = cv2.morphologyEx(out, cv2.MORPH_DILATE, kernel2)
    _save_img(out, "4.morphology.3.jpg")
    return out


def _extract_photo_rectangles(src):
    """
    Извлечение прямоугольников с фотографиями из скана
    """
    src = _make_border(src)  # добавим поля
    thresh = _threshold(src)  # бинаризация
    processed = _prepare_borders(thresh)  # Улучшение обработки промежутков

    # Поиск контуров
    contours, _ = cv2.findContours(processed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    with_rects = src.copy()
    extracted_images = []
    for contour in contours:
        # Получение ограничивающего прямоугольника
        x, y, w, h = cv2.boundingRect(contour)
        print(x, y, w, h)

        # Прямоугольник
        cv2.rectangle(with_rects, (x, y), (x + w, y + h), (0, 255, 0), 2)

        # Пропуск мелких контуров
        width, height = src.shape[:2]
        if w < width * 0.20 or h < height * 0.20:
            continue

        # Вырезание области из исходного изображения
        roi = src[y : y + h, x : x + w]
        # Конвертация обратно в PIL Image
        pil_roi = roi.copy()
        # pil_roi = Image.fromarray(cv2.cvtColor(roi, cv2.COLOR_BGR2RGB))
        extracted_images.append(pil_roi)

    _save_img(with_rects, "5.contours.jpg")
    return extracted_images


def process_image(image_path):
    src_image = _read_cv2_image(image_path)
    images = _extract_photo_rectangles(src_image)
    return images


if __name__ == "__main__":
    images = process_image("src_img/scan_100.jpg")
    for i, image in enumerate(images):
        cv2.imwrite(f"out_img/out_{i}.jpg", image)
        # image.save(f"out_img/out_{i}.jpg")
