from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer


def register_fonts():
    """Регистрация шрифтов DejaVu Sans для поддержки русского языка"""
    try:
        # Путь к папке со шрифтами относительно корня проекта
        ttf_dir = Path(__file__).parent.parent.parent.parent / "ttf"

        pdfmetrics.registerFont(TTFont("DejaVuSans", str(ttf_dir / "DejaVuSans.ttf")))
        pdfmetrics.registerFont(
            TTFont("DejaVuSans-Bold", str(ttf_dir / "DejaVuSans-Bold.ttf"))
        )
        pdfmetrics.registerFont(
            TTFont("DejaVuSans-Oblique", str(ttf_dir / "DejaVuSans-Oblique.ttf"))
        )
        pdfmetrics.registerFont(
            TTFont(
                "DejaVuSans-BoldOblique", str(ttf_dir / "DejaVuSans-BoldOblique.ttf")
            )
        )

        return True
    except Exception as e:
        print(f"Ошибка регистрации шрифтов: {e}")
        return False


def create_pdf_from_text(
    text: str, output_path: str, title: str = "Результат обработки ИИ"
) -> bool:
    """
    Создает PDF файл из текста ответа ИИ

    Args:
        text: Текст для создания PDF
        output_path: Путь для сохранения PDF файла
        title: Заголовок документа

    Returns:
        True если успешно, False в случае ошибки
    """
    try:
        # Регистрируем шрифты
        if not register_fonts():
            raise Exception("Не удалось зарегистрировать шрифты")

        # Создаем директорию, если её нет
        output_dir = Path(output_path).parent
        output_dir.mkdir(parents=True, exist_ok=True)

        body_font = "DejaVuSans"
        heading_font = "DejaVuSans-Bold"

        # Создаем документ
        doc = SimpleDocTemplate(
            output_path,
            pagesize=A4,
            rightMargin=2.5 * cm,
            leftMargin=2.5 * cm,
            topMargin=2.5 * cm,
            bottomMargin=2.5 * cm,
        )

        story = []
        styles = getSampleStyleSheet()

        # Стиль заголовка
        title_style = ParagraphStyle(
            "CustomTitle",
            parent=styles["Heading1"],
            fontSize=18,
            textColor=HexColor("#1a1a1a"),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName=heading_font,
        )

        # Стиль основного текста
        body_style = ParagraphStyle(
            "CustomBody",
            parent=styles["BodyText"],
            fontSize=11,
            textColor=HexColor("#1a1a1a"),
            alignment=TA_JUSTIFY,
            spaceAfter=12,
            leading=16,
            fontName=body_font,
        )

        # Добавляем заголовок
        story.append(Paragraph(title, title_style))
        story.append(Spacer(1, 0.5 * cm))

        # Разбиваем текст на параграфы и добавляем
        paragraphs = text.strip().split("\n\n")
        for para in paragraphs:
            if para.strip():
                # Заменяем переносы строк внутри параграфа на пробелы
                para_clean = para.replace("\n", " ").strip()
                story.append(Paragraph(para_clean, body_style))

        # Генерируем PDF
        doc.build(story)
        return True

    except Exception as e:
        print(f"Ошибка создания PDF: {e}")
        return False
