from paddleocr import PaddleOCR

_ocr = None
_ocr_init_error: Exception | None = None


def get_ocr():
    global _ocr, _ocr_init_error
    if _ocr_init_error is not None:
        raise _ocr_init_error
    if _ocr is None:
        try:
            _ocr = PaddleOCR(use_angle_cls=True, lang="ru")
        except Exception as e:
            _ocr_init_error = e
            raise
    return _ocr


def run_ocr_on_image(ocr, image_path: str):
    """
    совместимый вызов ocr: старые версии принимают cls=, новые — нет.
    """
    try:
        return ocr.ocr(image_path, cls=True)
    except TypeError:
        return ocr.ocr(image_path)


def ocr_result_lines(result) -> list[str]:
    """
    строки текста из результата paddleocr, независимо от версии.

    paddleocr 3.x отдаёт OCRResult (словарь) с ключом rec_texts;
    2.x — список блоков вида [box, (text, score)].
    """
    lines: list[str] = []
    for block in result or []:
        if block is None:
            continue
        # 3.x: словарь с готовым списком строк
        rec_texts = block.get("rec_texts") if isinstance(block, dict) else None
        if rec_texts is not None:
            lines.extend(t.strip() for t in rec_texts if isinstance(t, str) and t.strip())
            continue
        # 2.x: перебор распознанных строк блока
        for item in block:
            try:
                text = item[1][0]
            except (TypeError, IndexError, KeyError):
                continue
            if isinstance(text, str) and text.strip():
                lines.append(text.strip())
    return lines
